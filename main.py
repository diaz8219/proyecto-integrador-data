import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import mysql.connector
from mysql.connector import Error

sql_file_path_group = "./input/GroupInputQuery.sql"
sql_file_path_students = "./input/StudentsInputQuery.sql"

conn = None

df = pd.DataFrame()

# Si el archivo dentro de la variable existe, abrir archivo
if sql_file_path_group:
    try:
        with open(sql_file_path_group, "r", encoding = "latin-1") as f:
            sql_query = f.read()

    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en la carpeta {sql_file_path_group}")

        sql_query = None

if sql_file_path_students:
    try:
        with open(sql_file_path_students, "r", encoding = "latin-1") as f:
            sql_query2 = f.read()

    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en la carpeta {sql_file_path_students}")

        sql_query2 = None

if sql_query:
    try:
        conn = mysql.connector.connect(
            host = "127.0.0.1",
            port = 3306,
            user = "root",
            password = "",
            database = "bd_estadisticas" 
        )

        group_df = pd.read_sql(sql_query, conn)
        student_df = pd.read_sql(sql_query2, conn)
    except Error as e:
        print(f"Error al conectar o ejecutar la consulta: {e}")
    finally:
        if conn is not None and conn.is_connected():
            conn.close()
            print("\nConexión a la base de datos cerrada.")

# Convirtiendo valores numericos a texto
student_df["genero"] = student_df["genero"].astype(str)
student_df.loc[student_df["genero"] == "0", "genero"] = "masculino"
student_df.loc[student_df["genero"] == "1", "genero"] = "femenino"

# Convirtiendo valores de texto a numericos
student_df.loc[student_df["estado"] == "AUSENTE", "estado"] = "0"
student_df.loc[student_df["estado"] == "PRESENTE", "estado"] = "1"
student_df["estado"] = student_df["estado"].astype("int")

# Agrupando datos
assistances = (
    student_df.groupby("estudiante_id")
    .agg(
        genero = ("genero", "first"),
        programa = ("programa", "first"),
        semestre_estudiante = ("semestre_estudiante", "first"),
        total_asistencias = ("estado", "count"),
        total_presentes = ("estado", "sum")
    )
)

assistances["total_ausentes"] = assistances["total_asistencias"] - assistances["total_presentes"]
assistances["porcentaje_asistencia"] = (assistances["total_presentes"] / assistances["total_asistencias"]) * 100

corr_col = [
    "total_asistencias",
    "total_presentes",
    "total_ausentes",
    "porcentaje_asistencia"
]

corr = assistances[corr_col].corr()

# Generación de heatmap
plt.figure(figsize = (8, 6))
plt.imshow(corr, cmap = 'coolwarm', interpolation = 'nearest')
plt.title("Correlación de Asistencia", fontsize = 14, pad = 15)
plt.colorbar(label = 'Coeficiente de correlación')

plt.xticks(range(len(corr)), corr.columns, rotation=45, ha='right')
plt.yticks(range(len(corr)), corr.index)

plt.grid(False)

for i in range(len(corr.columns)):
    for j in range(len(corr.columns)):
        text = f"{corr.iloc[i, j]:.2f}"
        plt.text(j, i, text, ha='center', va='center', color='black', fontsize=9)

# Creando descripción de asistencias
mask = group_df["total_asistencias"].describe()
mask.to_csv("./output/DescribeOutput.csv", index = False)
output_check = "./output/DescribeOutput.csv"

if output_check:
    print("Archivo './output/DescribeOutput.csv' ha sido creado exitosamente.")

# Mostrando heatmap
plt.tight_layout()
plt.show()