import os
import re
import pandas as pd
import matplotlib.pyplot as plt


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9áéíóúñü]+", "_", text)
    text = text.strip("_")
    return text[:50] or "chart"


def create_chart(
    data: list[dict],
    chart_type: str,
    title: str,
    x_column: str | None = None,
    y_column: str | None = None,
    color_column: str | None = None,
    output_dir: str = "outputs/charts"
) -> str:
    if not data:
        raise ValueError("No hay datos para graficar")

    os.makedirs(output_dir, exist_ok=True)

    df = pd.DataFrame(data)

    if df.shape[1] < 2:
        raise ValueError("Se necesitan al menos 2 columnas para graficar")

    x_col = x_column or df.columns[0]
    y_col = y_column or df.columns[1]

    path = os.path.join(output_dir, f"{slugify(title)}.png")

    plt.figure(figsize=(10, 6))

    # line
    if chart_type == "line":
        plt.plot(df[x_col], df[y_col], marker="o")

    # pie
    elif chart_type == "pie":
        plt.pie(df[y_col], labels=df[x_col], autopct="%1.1f%%")

    # bar
    elif chart_type == "bar":
        plt.bar(df[x_col], df[y_col])

    # scatter
    elif chart_type == "scatter":
        plt.scatter(df[x_col], df[y_col])

    # heatmap
    elif chart_type == "heatmap":
        plt.imshow(df.corr(), cmap="coolwarm")
        plt.colorbar()

    plt.title(title)
    plt.xlabel(x_col)

    if chart_type != "pie":
        plt.ylabel(y_col)
        plt.xticks(rotation=45, ha="right")

    plt.tight_layout()
    plt.savefig(path)
    plt.close()

    return path