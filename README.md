# Final-PEF

# Enunciado Práctico: Análisis Eficiente de Redes Sociales

Una red social ha recopilado datos de las interacciones entre sus usuarios durante un mes. Los datos incluyen información sobre "likes", "comentarios" y "compartidos" que cada usuario ha recibido de otros usuarios. El archivo tiene el siguiente formato:

`User_ID | Liked_By | Commented_By | Shared_By`

### Ejemplo de algunas líneas del archivo:

```
1001 | 1010,1009,1008 | 1012,1013 | 1014
1002 | 1010,1011 | 1009,1014,1015 | 1010,1011
1003 | 1001,1005 | 1007 |
```

Donde:
*   **User_ID:** ID del usuario que ha recibido las interacciones.
*   **Liked_By:** IDs de los usuarios que han dado un "like" al contenido.
*   **Commented_By:** IDs de los usuarios que han comentado.
*   **Shared_By:** IDs de los usuarios que han compartido el contenido.

## La tarea es desarrollar un programa en Python que procese eficientemente este archivo (de gran tamaño) y realice las siguientes tareas:

### 1. Lectura Eficiente del Archivo
Dado que el archivo puede ser muy grande, usar la técnica de lectura por bloques (batching) para cargar y procesar los datos en bloques de 50,000 líneas.

### 2. Cálculo de Métricas por Usuario
*   Para cada usuario, calcular el total de interacciones recibidas (sumando "likes", "comentarios" y "compartidos").
*   Calcular también cuál es el tipo de interacción más frecuente para cada usuario (like, comentario o compartido).

### 3. Ranking de Popularidad
*   Determinar los 10 usuarios más populares basados en el total de interacciones recibidas.
*   Calcular el porcentaje de cada tipo de interacción (likes, comentarios, compartidos) sobre el total de interacciones recibidas por los 10 usuarios más populares.

### 4. Uso de Estructuras de Datos Adecuadas
*   Utilizar un diccionario para almacenar las métricas de cada usuario y asegurar de que el acceso a los datos sea eficiente.
*   Para las listas de interacciones (likes, comentarios, compartidos), usar conjuntos (set) para eliminar duplicados y optimizar la búsqueda.

### 5. Optimización del Código
*   Analizar el programa en busca de oportunidades de optimización. Asegurar de no realizar operaciones costosas dentro de bucles innecesarios.
*   Utilizar generadores donde sea posible para reducir el uso de memoria en grandes volúmenes de datos.

### 6. Concurrencia y Paralelismo
*   Implementar la opción de procesar el archivo en paralelo usando hilos o procesos, dividiendo los bloques de datos entre varios hilos para mejorar la velocidad del procesamiento.

### 7. Exportación de Resultados
*   Una vez calculadas las métricas, exportar los resultados a un archivo CSV con las columnas: `User_ID`, `Total_Interactions`, `Most_Frequent_Interaction`.
*   Además, exportar un segundo archivo con el ranking de los 10 usuarios más populares y el porcentaje de cada tipo de interacción.

### 8. Profiling y Testing
*   Utilizar `cProfile` o `timeit` para identificar las partes más lentas de tu programa.
*   Escribir pruebas con `pytest` para verificar el correcto cálculo de las métricas y la eliminación de duplicados en las interacciones.

### 9. Documentación y Buenas Prácticas
*   Asegurar de documentar cada función y explicar cómo las decisiones de diseño ayudan a la eficiencia del código.
*   Seguir buenas prácticas como evitar la optimización prematura y realizar cambios solo en las partes más críticas tras el análisis de perfilado.

### Consideraciones Adicionales:
*   El archivo puede ser muy grande (más de 1 GB), por lo que no debe cargarse todo en memoria.
*   Se espera que el programa sea capaz de procesar los datos en menos de 5 minutos, utilizando técnicas de concurrencia o paralelismo si es necesario.

---

## Explicación de cómo cubre los temas:

*   **Optimización Algorítmica:** Los estudiantes deben pensar en cómo optimizar el cálculo de métricas y el manejo de grandes volúmenes de datos.
*   **Uso Eficiente de Recursos:** Se pide la lectura por lotes y el uso de generadores, lo que obliga a los estudiantes a minimizar el uso de memoria.
*   **Estructuras de Datos Adecuadas:** El uso de diccionarios y conjuntos ayuda a manejar eficientemente los datos y eliminar duplicados.
*   **Optimización del Código:** Los estudiantes deben identificar posibles ineficiencias en el código y aplicar técnicas de optimización.
*   **Consideraciones de Entrada/Salida (E/S):** La lectura en bloques y la escritura de resultados en archivos CSV refleja la necesidad de optimizar las operaciones de E/S.
*   **Concurrencia y Paralelismo:** Se pide explícitamente usar concurrencia o paralelismo para procesar grandes volúmenes de datos de manera eficiente.
*   **Profiling y Testing:** Los estudiantes deben usar herramientas de profiling para identificar cuellos de botella y escribir pruebas unitarias con `pytest`.
*   **Documentación y Buenas Prácticas:** Se les pide documentar el código y justificar sus decisiones de diseño en función de la eficiencia.
*   Ver qué pueden utilizar de IA para mejorar el programa.