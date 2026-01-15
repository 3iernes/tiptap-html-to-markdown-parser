from parser.parser import parse_document

print("Pegá HTML (línea vacía para terminar):")

lines = []
while True:
    try:
        line = input()
    except EOFError:
        break

    if line.strip() == "":
        break

    lines.append(line)

html = "\n".join(lines)

print("\n--- MARKDOWN OUTPUT ---\n")
print(parse_document(html))
