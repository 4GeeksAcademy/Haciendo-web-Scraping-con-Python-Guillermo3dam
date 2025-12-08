import os
from bs4 import BeautifulSoup
import requests
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# Scraping
url = "https://en.wikipedia.org/wiki/List_of_Spotify_streaming_records"
headers = {"User-Agent": "Mozilla/5.0"}
response = requests.get(url, headers=headers)
print(response.status_code)

tables = pd.read_html(response.text)
df = tables[0]

# Limpiar datos
df = df.fillna("—")
df = df.drop(df.index[-1])  # eliminar ultima fila inutil

# Convertir tipos de datos para visualizar
df["Streams (billions)"] = pd.to_numeric(df["Streams (billions)"], errors="coerce")
df["Release date"] = pd.to_datetime(df["Release date"], errors="coerce")
df["Year"] = df["Release date"].dt.year

# Guardar en SQLite
conn = sqlite3.connect("spotify_streaming.sqlite")
df.to_sql("streaming_records", conn, if_exists="replace", index=False)
df_sql = pd.read_sql("SELECT * FROM streaming_records", conn)
conn.close()

print("### Datos almacenados en SQLite ###")
print(df_sql)

print("Filas SQL:", len(df_sql))
print("Filas DataFrame:", len(df))

# Grafico 1: Top 10 canciones mas reproducidas
top10 = df.nlargest(10, "Streams (billions)")
plt.figure(figsize=(14,6))
sns.barplot(
    data=top10,
    x="Streams (billions)",
    y="Song",
    color="skyblue",
    edgecolor="black"
)
for i, v in enumerate(top10["Streams (billions)"]):
    plt.text(v + 0.02, i, f"{v:.2f}", va="center")
plt.title("Las 10 canciones más reproducidas en Spotify")
plt.xlabel("Reproducciones (en miles de millones)")
plt.ylabel("Canción")
plt.tight_layout()
plt.savefig("top10_canciones.png")
plt.show()

# Grafico 2: Top artistas con mas canciones
top_artists = df["Artist(s)"].value_counts().nlargest(10)
plt.figure(figsize=(10,5))
sns.barplot(x=top_artists.values, y=top_artists.index, color="salmon", edgecolor="black")
plt.title("Artistas con más canciones en el Top")
plt.xlabel("Número de canciones")
plt.ylabel("Artista")
plt.tight_layout()
plt.savefig("artistas_con_mas_canciones.png")

plt.show()

# Grafico 3: Numero de canciones por año de lanzamiento
plt.figure(figsize=(14,5))
sns.countplot(
    data=df,
    x="Year",
    color="mediumseagreen",
    order=sorted(df["Year"].dropna().unique())
)
plt.title("Número de canciones en el top por año de lanzamiento")
plt.xlabel("Año")
plt.ylabel("Total")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("Lanzamiento_canciones_por_año.png")

plt.show()
