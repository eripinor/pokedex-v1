# Pokédex

Análisis de 1.025 Pokémon para comparar nueve generaciones y descubrir qué cambia al evolucionar.

**[Abrir la Pokédex en Streamlit](https://pokedex-v1.streamlit.app/)** · [Panel de Power BI](panel.pbix) · [Cuaderno de análisis](notebooks/04_analisis.ipynb)

| Pokédex en Streamlit | Panel de Power BI |
| --- | --- |
| [![Inicio de la Pokédex con los filtros, el mapa de Kanto y la ficha de Tinkaton](docs/img/app.png)](docs/img/app.png) | [![Panel sin filtros con la frecuencia de los tipos, la media por generación y los totales múltiplos de cinco](docs/img/panel.png)](docs/img/panel.png) |

La portada de Streamlit muestra **94 legendarios y míticos**. En Power BI, el filtro [Legendario → Sí](docs/img/filtros.png) deja **71 Pokémon**. Los 23 restantes son míticos.

## Tres conclusiones del análisis

### En 481 de las 484 evoluciones aumenta la suma de las estadísticas base

Las tres excepciones parten de dos Pokémon. Scyther conserva sus 500 puntos tanto si evoluciona a Scizor como a Kleavor. Nincada es el único que pierde puntos al evolucionar. Pasa de 266 a 236 al convertirse en Shedinja.

### La novena generación supera a la primera en 49,75 puntos de media

La primera generación tiene una media de 407,64 puntos y la novena, de 457,39. ¿Cuánto cambia la comparación si se excluyen los legendarios y los míticos? La novena sigue por delante, con 444,46 puntos frente a los 400,92 de la primera.

### En 814 de los 1.025 Pokémon, el total de puntos acaba en 0 o en 5

Los tres totales más frecuentes son 600, 500 y 570. Los doce siguientes también terminan en 0 o en 5. A partir de esa coincidencia se ha calculado qué porcentaje de toda la Pokédex tiene un total múltiplo de cinco. El resultado es el **79,41 %**.

## Pregunta propia

**¿Qué tipos de Pokémon mejoran más al evolucionar?**

Los Pokémon de tipo Dragón son los que más puntos tienen de media. ¿También son los que más ganan al evolucionar?

Noibat suma 245 puntos y Noivern, 535. La mejora es de 290 puntos. Se ha calculado esa diferencia para cada una de las 484 evoluciones.

Noibat es de tipo Volador y Dragón. Para que sus 290 puntos no aparezcan en dos grupos, cada evolución se ha asignado al tipo principal del Pokémon de origen. En este caso, Volador.

**Volador ocupa el primer puesto con una mejora media de 180 puntos**, seguido de Hielo (165,15) y Lucha (162). Dragón queda octavo (145,63). La media de Volador se basa en solo tres evoluciones.

<details>
<summary>Ver las otras nueve preguntas y sus respuestas</summary>

**1. ¿Qué tipo es el más común? ¿Y el más raro?**

Contando tanto el tipo principal como el secundario, Agua es el más común (154 Pokémon) y Hielo, el menos frecuente (48).

**2. ¿Qué tipo es el más fuerte?**

Se ha comparado la media del total de estadísticas base. Dragón encabeza la lista con 504,76 puntos y mantiene el primer puesto al excluir a los legendarios y míticos, con 467,55.

**3. ¿Son más fuertes los Pokémon de las generaciones nuevas?**

La novena generación tiene la media más alta, aunque algunas generaciones quedan por debajo de la anterior. De la cuarta a la quinta, por ejemplo, la media baja de 445,57 a 425,76 puntos.

**4. ¿Qué hace legendario a un legendario?**

Para identificar a los legendarios y míticos, se han seleccionado los Pokémon con al menos 500 puntos y un valor de `ratio_captura` de 60 o menos.

De los 282 seleccionados, 86 eran legendarios o míticos y 196 se colaron en el grupo. Slaking, por ejemplo, cumple los dos requisitos con 670 puntos y un ratio de 45. La regla también dejó fuera a 8 de los 94, entre ellos Cosmog, que suma 200 puntos.

**5. ¿Los más altos pesan más? ¿Quién se sale de la línea?**

Los Pokémon más altos tienden a pesar más. La correlación de Pearson entre altura y peso es de 0,63. Cosmoem y Celesteela pesan exactamente lo mismo, 999,9 kg, aunque el primero mide 0,1 m y el segundo, 9,2 m.

**6. ¿Evolucionar siempre te hace más fuerte?**

En 481 casos aumenta el total, en dos se mantiene y en uno disminuye. Magikarp y Feebas son los que más ganan. Ambos pasan de 200 a 540 puntos al evolucionar a Gyarados y Milotic, respectivamente.

**7. ¿Las estadísticas salen al azar o las ha puesto alguien a mano?**

Hay 36 Pokémon con 600 puntos, 33 con 500 y 30 con 570. Que se repitan esos totales no demuestra que se hayan asignado a mano. Los archivos descargados recogen las estadísticas de cada Pokémon, pero no cómo se eligieron.

**8. ¿Diseñan igual a los machos que a las hembras?**

Entre los 26 Pokémon exclusivamente machos hay 7 legendarios. Entre los 37 exclusivamente hembras hay 4. Para comparar los dos grupos sin ese desequilibrio, se han vuelto a calcular las medias excluyendo a los legendarios.

El ataque físico medio sigue siendo mayor en el grupo de machos (91,26 frente a 54,36). En el ataque especial ocurre lo contrario. Las hembras alcanzan 67,70 puntos de media y los machos, 52,84.

**9. ¿Los Pokémon han sido siempre como hoy?**

Se han registrado 24 cambios de tipo. Dos Pokémon incorporaron el tipo Acero y 22, el tipo Hada. Clefairy, por ejemplo, aparece en la primera generación como tipo Hada porque la tabla muestra su tipo actual. En el historial figura como Normal hasta la quinta generación.

[Consultar los cálculos y gráficos de las diez preguntas](notebooks/04_analisis.ipynb)

</details>

## Datos y limpieza

Se descargaron de [PokéAPI](https://pokeapi.co/) dos archivos JSON por Pokémon, uno con sus características y otro con los datos de su especie. De los 2.050 archivos se ha obtenido una tabla de **1.025 filas y 25 columnas**, con un único registro por identificador.

- Se han traducido los tipos al castellano y se han eliminado los saltos de línea de las descripciones en español.
- La altura venía en decímetros y el peso en hectogramos. Se han dividido ambos valores entre diez para pasarlos a metros y kilogramos. En Power BI se ha comprobado que Pikachu mide **0,4 m** y pesa **6 kg**.
- El total se ha calculado sumando PS, ataque, defensa, ataque especial, defensa especial y velocidad.
- Se han conservado los valores nulos. Los 499 registros sin `tipo_2` corresponden a Pokémon de un solo tipo. En cambio, los 639 registros sin `habitat` indican que PokéAPI no aporta ese dato.

Power BI lee el [CSV](data/pokemon.csv). El análisis y la aplicación consultan la [base de datos SQLite](data/pokemon.db).

## Cómo ejecutar el proyecto

### Abrir la aplicación en local

La aplicación se ha probado con Python 3.14. La base de datos ya está incluida en el repositorio. Con Git y Python instalados, abrir PowerShell y ejecutar estos comandos.

```powershell
git clone https://github.com/eripinor/pokedex-v1.git
cd pokedex-v1
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Si el repositorio ya está descargado, empezar en su carpeta principal y omitir las dos primeras líneas. Las imágenes y los mapas necesitan conexión a Internet.

### Reproducir el análisis

En Jupyter, seleccionar el entorno `.venv` y ejecutar los cuadernos desde `notebooks/` en este orden.

| Cuaderno | Resultado |
| --- | --- |
| [01 · Descarga](notebooks/01_descarga.ipynb) | Guarda los JSON originales en `data/raw/pokemon/` y `data/raw/species/`. Si un archivo ya existe, evita descargarlo de nuevo. |
| [02 · Limpieza](notebooks/02_limpieza.ipynb) | Transforma los JSON, comprueba los identificadores y genera `data/pokemon.csv`. |
| [03 · Base de datos](notebooks/03_base_de_datos.ipynb) | Crea o reemplaza la tabla `pokemon` en SQLite y ejecuta las consultas SQL. |
| [04 · Análisis](notebooks/04_analisis.ipynb) | Lee la tabla y reproduce las diez preguntas con sus resultados y gráficos. |

Para repetir solo el análisis, basta con ejecutar el cuarto cuaderno sobre la base de datos incluida. Para consultar el panel, abrir [panel.pbix](panel.pbix) en Power BI Desktop.

## Decisiones y límites del análisis

### ¿Cómo se han contado los Pokémon de dos tipos?

Si solo se cuenta el tipo principal, Bulbasaur aparece en Planta y se queda fuera de Veneno. Para incluirlo en las dos categorías, se ha creado en Power BI una tabla de tipos relacionada con la tabla de Pokémon por su identificador.

Las barras suman **1.551 apariciones** porque a los 1.025 Pokémon se añaden los 526 que tienen un segundo tipo. La tarjeta del total cuenta cada identificador una sola vez.

### ¿Qué cambia si al evolucionar se mantienen los puntos?

Scyther y Scizor suman 500 puntos cada uno.<br>
Al evolucionar, el ataque sube de 110 a 130 y la defensa de 80 a 100.<br>
La velocidad baja de 105 a 65, justo los 40 puntos que se ganan entre ataque y defensa.

### ¿Por qué destaca tanto el tipo Volador?

Rookidee gana 120 puntos al evolucionar a Corvisquire. En el siguiente paso, de Corvisquire a Corviknight, gana otros 130. La tercera evolución del grupo, de Noibat a Noivern, aporta 290 puntos.

La media de las tres es de **180 puntos**. Al quitar el caso de Noibat, baja a **125** y solo quedan dos pasos de una misma cadena evolutiva.

## Uso de IA

Se han utilizado herramientas de inteligencia artificial para resolver dudas técnicas, generar y revisar código, corregir errores y preparar la documentación.
La definición de los objetivos del proyecto, las pruebas de las soluciones propuestas y la decisión sobre qué cambios incorporar han correspondido a la autora.

## Autoría

**Erika Pinel Ortega · *Data Analyst***

- [GitHub](https://github.com/eripinor)
- [LinkedIn](https://www.linkedin.com/in/erika-pinel/)
- [CV online](https://eripinor.github.io/)
