from bs4 import BeautifulSoup, NavigableString, Tag


def parse_document(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    md = ""

    for node in soup.body.contents if soup.body else soup.contents:
        md += parse_block(node)

    return md.strip() + "\n"


def parse_block(node, depth=0) -> str:
    if isinstance(node, NavigableString):
        return ""

    if not isinstance(node, Tag):
        return ""

    # Headings
    if node.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
        level = int(node.name[1])
        return f"{'#' * level} {parse_inline(node)}\n\n"

    # Paragraph
    if node.name == "p":
        text = parse_inline(node)
        return f"{text}\n\n" if text else ""

    # Task list
    if node.name == "ul" and "task-list" in node.get("class", []):
        return parse_task_list(node, depth)

    # Bullet / ordered list
    if node.name in ["ul", "ol"]:
        return parse_list(node, depth)

    return ""


def parse_task_list(ul: Tag, depth: int) -> str:
    md = ""

    for li in ul.find_all("li", recursive=False):
        checked = li.get("data-checked") == "true"
        checkbox = "[x]" if checked else "[ ]"
        indent = "  " * depth

        content_div = li.find("div", recursive=False)

        # Texto del item
        text = ""
        if content_div:
            p = content_div.find("p", recursive=False)
            if p:
                text = parse_inline(p)

        md += f"{indent}- {checkbox} {text}\n"

        # Listas anidadas
        if content_div:
            for nested_ul in content_div.find_all("ul", recursive=False):
                if "task-list" in nested_ul.get("class", []):
                    md += parse_task_list(nested_ul, depth + 1)
                else:
                    md += parse_list(nested_ul, depth + 1)

    return md + "\n"


def parse_list(list_node: Tag, depth: int) -> str:
    md = ""
    is_ordered = list_node.name == "ol"

    for index, li in enumerate(list_node.find_all("li", recursive=False), start=1):
        indent = "  " * depth
        prefix = f"{index}." if is_ordered else "-"

        md += f"{indent}{prefix} {parse_inline(li)}\n"

        nested = li.find(["ul", "ol"], recursive=False)
        if nested:
            md += parse_list(nested, depth + 1)

    return md + "\n"


def parse_inline(node) -> str:
    md = ""

    for child in node.children:
        if isinstance(child, NavigableString):
            md += child.strip()

        elif isinstance(child, Tag):
            if child.name == "strong":
                md += f"**{parse_inline(child)}**"

            elif child.name == "em":
                md += f"*{parse_inline(child)}*"

            elif child.name == "u":
                md += f"__{parse_inline(child)}__"

            elif child.name == "p":
                md += parse_inline(child)

            else:
                md += parse_inline(child)

    return md.strip()
