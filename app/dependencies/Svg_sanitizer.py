import re
import xml.etree.ElementTree as ET

from defusedxml import ElementTree as DET
from defusedxml.common import DefusedXmlException

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"

MAX_BYTES = 256 * 1024
MAX_ELEMENTS = 5000
MAX_DEPTH = 40


class SvgError(ValueError):
    """فایل SVG معتبر یا قابل‌قبول نیست."""


ALLOWED_TAGS = {
    "svg",
    "g",
    "defs",
    "symbol",
    "use",
    "title",
    "desc",
    "path",
    "circle",
    "ellipse",
    "line",
    "polyline",
    "polygon",
    "rect",
    "linearGradient",
    "radialGradient",
    "stop",
    "clipPath",
    "mask",
    "text",
    "tspan",
    "style",
}

ALLOWED_ATTRS = {
    # ساختار
    "viewBox",
    "width",
    "height",
    "preserveAspectRatio",
    "id",
    "class",
    "role",
    "aria-label",
    "aria-hidden",
    "focusable",
    "version",
    # شکل‌ها
    "d",
    "x",
    "y",
    "cx",
    "cy",
    "r",
    "rx",
    "ry",
    "x1",
    "y1",
    "x2",
    "y2",
    "points",
    "fx",
    "fy",
    "offset",
    # رنگ و خط
    "fill",
    "fill-rule",
    "fill-opacity",
    "clip-rule",
    "opacity",
    "stroke",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "stroke-dasharray",
    "stroke-dashoffset",
    "stroke-opacity",
    "stop-color",
    "stop-opacity",
    "style",
    # تبدیل و ارجاع داخلی
    "transform",
    "gradientUnits",
    "gradientTransform",
    "clip-path",
    "mask",
    # متن
    "font-family",
    "font-size",
    "font-weight",
    "text-anchor",
}

# تگ‌هایی که متن داخلشون نگه داشته می‌شه
TEXT_TAGS = {"title", "desc", "text", "tspan", "style"}

_URL_RE = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.IGNORECASE)
_STRIP_RE = re.compile(r"[\s\x00-\x1f]+")
_BAD_SUBSTRINGS = (
    "javascript:",
    "vbscript:",
    "data:",
    "<script",
    "@import",
    "expression(",
    "-moz-binding",
    "behavior:",
)


def _split(name: str) -> tuple[str, str]:
    if name.startswith("{"):
        ns, local = name[1:].split("}", 1)
        return ns, local
    return "", name


def _is_safe_value(value: str) -> bool:
    """مقدار ویژگی یا CSS نباید اسکریپت یا منبع خارجی داشته باشه."""
    compact = _STRIP_RE.sub("", value.lower())  # java\nscript: هم گرفته می‌شه
    if any(bad in compact for bad in _BAD_SUBSTRINGS):
        return False
    for match in _URL_RE.finditer(value):
        if not match.group(2).strip().startswith("#"):
            return False
    return True


def _clean_element(
    src: ET.Element, depth: int, counter: list[int]
) -> ET.Element | None:
    ns, local = _split(src.tag)
    if ns != SVG_NS or local not in ALLOWED_TAGS:
        return None

    counter[0] += 1
    if counter[0] > MAX_ELEMENTS:
        raise SvgError("SVG too complex")
    if depth > MAX_DEPTH:
        raise SvgError("SVG too deeply nested")

    out = ET.Element(f"{{{SVG_NS}}}{local}")

    for key, value in src.attrib.items():
        attr_ns, attr = _split(key)

        # href فقط به عنصر داخل همین فایل (#id)
        if attr == "href" and attr_ns in ("", XLINK_NS):
            if value.strip().startswith("#") and _is_safe_value(value):
                out.set(f"{{{XLINK_NS}}}href" if attr_ns else "href", value.strip())
            continue

        if attr_ns:  # inkscape:, sodipodi: و... حذف
            continue
        if attr not in ALLOWED_ATTRS:  # on*, و هر چیز ناشناخته حذف
            continue
        if not _is_safe_value(value):
            continue
        out.set(attr, value)

    if local in TEXT_TAGS and src.text and src.text.strip():
        if local == "style" and not _is_safe_value(src.text):
            return None
        out.text = src.text.strip()

    for child in src:
        cleaned = _clean_element(child, depth + 1, counter)
        if cleaned is not None:
            out.append(cleaned)

    return out


def sanitize_svg(data: bytes) -> bytes:
    """فایل SVG رو می‌گیره و نسخه‌ی پاک‌شده رو برمی‌گردونه. اگه معتبر نباشه SvgError می‌ده."""
    if not data or len(data) > MAX_BYTES:
        raise SvgError("SVG empty or too large")

    try:
        root = DET.fromstring(data)  # DTD/entity ممنوع (جلوی XXE و billion laughs)
    except (ET.ParseError, DefusedXmlException, ValueError, UnicodeError):
        raise SvgError("Invalid SVG file")

    if root.tag != f"{{{SVG_NS}}}svg":
        raise SvgError("Root element must be <svg> with the SVG namespace")

    cleaned = _clean_element(root, 0, [0])
    if cleaned is None:  # برای اطمینان؛ root بالا چک شده
        raise SvgError("Invalid SVG file")

    ET.register_namespace("", SVG_NS)
    ET.register_namespace("xlink", XLINK_NS)
    return ET.tostring(cleaned, encoding="unicode").encode("utf-8")
