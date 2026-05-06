from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse

app = FastAPI()
pastes = []
MAX_PASTES = 3

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Paste</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">
    <link rel="stylesheet" href="https://fonts.googleapis.com/icon?family=Material+Icons">
    <style>
        textarea  {{ font-size: small; font-family: monospace; field-sizing: content; }}
        summary   {{ display: flex; align-items: center; }}
        .copylink {{ color: inherit; text-decoration: none; cursor: pointer; margin-left: auto; margin-right: 10px; }}
    </style>
    <script>
        function copyText(id) {{
            const el = document.getElementById(id);
            if (el) navigator.clipboard.writeText(el.value);
        }}
    </script>
</head>
<body>
<main class="container">
    <h1>Paste</h1>
    <form method="POST" action="{action}">
        <textarea name="content" placeholder="[paste]" rows="10"></textarea>
        <input type="submit" class="outline" value="save">
        <hr>
    </form>
    {items}
</main>
</body>
</html>"""


def render(pastes, request: Request):
    action = request.url_for("pastebin")
    items = ""
    for i, content in enumerate(reversed(pastes)):
        items += f"""
        <details>
            <summary>
                {content[:25]} ...
                <a href="#" onclick="copyText('p{i}'); return false;" class="copylink">
                    <i class="material-icons">content_copy</i>
                </a>
            </summary>
            <textarea id="p{i}" readonly>{content}</textarea>
        </details>
        <hr>"""
    return TEMPLATE.format(items=items, action=action)


@app.get("/", response_class=HTMLResponse, name="index")
def index(request: Request):
    return render(pastes, request)


@app.post("/", response_class=HTMLResponse, name="/pastebin")
def create(request: Request, content: str = Form(default="")):
    #if content.strip():
    pastes.append(content)
    if len (pastes) > MAX_PASTES:
        pastes.pop(0)
    return render(pastes, request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
