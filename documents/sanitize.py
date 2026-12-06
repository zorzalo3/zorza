from html import escape
from html.parser import HTMLParser

ALLOWED_TAGS = {
    "a", "b", "blockquote", "br", "code", "div", "em", "h1", "h2", "h3",
    "h4", "h5", "h6", "hr", "i", "li", "ol", "p", "pre", "span", "strong",
    "sub", "sup", "u", "ul", "img", "table", "thead", "tbody", "tfoot",
    "tr", "td", "th", "caption",
}
VOID_TAGS = {"br", "hr", "img"}
DROP_CONTENT_TAGS = {"script", "style", "iframe", "object", "embed", "template"}
SAFE_URL_PREFIXES = ("http://", "https://", "mailto:", "/", "#")


class _Sanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_CONTENT_TAGS:
            self.skip += 1
            return
        if self.skip or tag not in ALLOWED_TAGS:
            return
        extra = ""
        if tag == "a":
            href = (dict(attrs).get("href") or "").strip()
            if href.lower().startswith(SAFE_URL_PREFIXES):
                extra = ' href="%s"' % escape(href, quote=True)
        elif tag == "img":
            a = dict(attrs)
            src = (a.get("src") or "").strip()
            if not src.lower().startswith(("http://", "https://", "/")):
                return
            extra = ' src="%s"' % escape(src, quote=True)
            if a.get("alt"):
                extra += ' alt="%s"' % escape(a["alt"], quote=True)
        self.out.append("<%s%s>" % (tag, extra))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in DROP_CONTENT_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip or tag not in ALLOWED_TAGS or tag in VOID_TAGS:
            return
        self.out.append("</%s>" % tag)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(escape(data, quote=False))


def sanitize_html(value):
    parser = _Sanitizer()
    parser.feed(value or "")
    parser.close()
    return "".join(parser.out)
