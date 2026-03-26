
#Importamos las librerias necesarias
# Name: dash
# Version: 2.18.2
# ---
# Name: plotly
# Version: 5.22.0
# ---
# Name: pandas
# Version: 2.2.2

import dash
from dash import Dash, dcc, html
from dash import dash_table
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objs as go
import pandas as pd

pd.options.mode.chained_assignment = None




# Carga de Archivos
# Cargar los datos desde los archivos CSV
df_1 = pd.read_csv('parte_1.csv', sep=",", low_memory=False)
df_2 = pd.read_csv('parte_2.csv', sep=",", low_memory=False)
df = pd.concat([df_1, df_2])

# Convertir la columna 'date' al tipo datetime
df['date'] = pd.to_datetime(df['date'], errors='coerce')  # Convertir fechas, manejar errores
df['year'] = df['date'].dt.year  # Añadir columna de año
df['month'] = df['date'].dt.month  # Añadir columna de mes

# Validar si hay valores nulos después de la conversión
if df['date'].isnull().any():
    df = df.dropna(subset=['date'])  # Eliminar filas con fechas inválidas




# Funciones 
# Función para calcular métricas básicas
def calcular_metricas_basicas(dataframe):
    """
    El objetivo de esta función es realizar los calculos y agrupaciones intermedios 
    que se requieren para para obtener las métricas básicas.
    Devolverá un diccionario con los datos que se piden
    """

    #Seleccionamos los valores únicos de cada columna seleccionado y sumamos los valores
    num_tiendas = dataframe['store_nbr'].nunique()
    num_productos = dataframe['family'].nunique()
    num_estados = dataframe['state'].nunique()

    return {
        "Número Total de Tiendas": num_tiendas,
        "Número Total de Productos": num_productos,
        "Total de Estados": num_estados
    }

# Función para generar gráficos básicos
def generar_graficos_basicos(dataframe):
    """
    Esta función genera estos gráficos de ventas:
        - Top 10 de productos más vendidos
        - Ventas mensuales
        - Ventas por estado

    Devuelve un diccionario con cada figura
    """

    # Gráfico de barras: Top 10 productos más vendidos
    ventas_por_producto = (
        dataframe.groupby('family')['sales']
        .sum()
        .nlargest(10)
        .reset_index()
    )
    fig_barras = go.Figure(
        data=[
            go.Bar(
                x=ventas_por_producto['family'],
                y=ventas_por_producto['sales'],
                marker=dict(color='#5bc0be', line=dict(width=3, color='#0b132b'))
            )
        ],
        layout=go.Layout(
            title='Top 10 Productos Más Vendidos',
            xaxis={'title': 'Producto'},
            yaxis={'title': 'Ventas Totales'},
            plot_bgcolor='#edf2f4',
            paper_bgcolor='#f9fafb',
            showlegend=False
        )
    )

    # Gráfico de líneas: Ventas mensuales
    ventas_mensuales = dataframe.groupby('month')['sales'].sum().reset_index()
    fig_lineas = go.Figure(
        data=[
            go.Scatter(
                x=ventas_mensuales['month'],
                y=ventas_mensuales['sales'],
                mode='lines+markers',
                line=dict(color='#ef476f', width=5),
                marker=dict(size=10, color='#ef476f')
            )
        ],
        layout=go.Layout(
            title='Ventas Mensuales',
            xaxis={'title': 'Mes'},
            yaxis={'title': 'Ventas Totales'},
            plot_bgcolor='#edf2f4',
            paper_bgcolor='#f9fafb',
            showlegend=False
        )
    )

    # Gráfico de barras: Ventas por estado 
    ventas_por_estado = dataframe.groupby('state')['sales'].sum().reset_index()
    ventas_por_estado = ventas_por_estado.sort_values(by='sales', ascending=False)
    fig_estados = go.Figure(
        data=[
            go.Bar(
                x=ventas_por_estado['state'],
                y=ventas_por_estado['sales'],
                marker=dict(color='#5bc0be', line=dict(width=3, color='#0b132b'))
            )
        ],
        layout=go.Layout(
            title={
                'text': 'Ventas Totales por Estado',
                'x': 0.5,  
                'xanchor': 'center'
            },
            xaxis={
                'title': 'Estado',
                'showgrid': False,
                'linecolor': '#adb5bd',
                'linewidth': 1
            },
            yaxis={
                'title': 'Ventas Totales',
                'showgrid': True,
                'gridcolor': '#dee2e6',
                'tickformat': ',.2s',  
                'ticksuffix': ''  
            },
            plot_bgcolor='#edf2f4',
            paper_bgcolor='#f9fafb',
            margin=dict(l=40, r=40, t=60, b=40), 
            showlegend=False
        )
    )

    return {
        "grafico_barras": fig_barras,
        "grafico_lineas": fig_lineas,
        "grafico_estados": fig_estados
    }

# Preparar datos para el heatmap
def preparar_datos_heatmap(dataframe):
    """
    Esta función prepara los datos para un heatmap interactivo que muestre:
    - Eje Y: Días de la semana
    - Eje X: Semanas del año
    - Color: Intensidad de ventas (suma de ventas)

    Devuelve un dataframe pivotado para el heatmap.
    """

    # Crear columnas necesarias para días de la semana y semanas del año
    dataframe['day_of_week'] = dataframe['date'].dt.day_name()
    dataframe['week'] = dataframe['date'].dt.isocalendar().week

    # Agrupar los datos por día de la semana y semana del año
    df_heatmap = dataframe.groupby(['day_of_week', 'week'])['sales'].sum().reset_index()

    # Ordenar los días de la semana en el orden correcto
    dias_ordenados = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df_heatmap['day_of_week'] = pd.Categorical(df_heatmap['day_of_week'], categories=dias_ordenados, ordered=True)

    # Pivotar los datos para crear la estructura del heatmap
    pivot_data = df_heatmap.pivot(index='day_of_week', columns='week', values='sales')

    # Reemplazar valores faltantes con 0
    return pivot_data.fillna(0)

# Las siguientes funciones, son funciones reutilizables que guardan
# características acerca del diseño de dropdowns, gráficas, ejees, tablas...
def _crear_selector_dropdown(id, label, opciones, default=None):
    return html.Div([
        html.Label(label, style={
            'fontSize': '20px',
            'font-family': 'Georgia, serif',
            'color': '#34495e',
            'margin-bottom': '10px',
            'textAlign': 'center'
        }),
        dcc.Dropdown(
            id=id,
            options=[{'label': str(opt), 'value': opt} for opt in sorted(opciones)],
            value=default,  # Seleccionar el valor predeterminado
            placeholder=f'Seleccione {label.lower()}',
            style={'width': '80%', 'margin': '0 auto'}
        )
    ], style={'margin-bottom': '20px', 'textAlign': 'center'})

def _estilo_metricas(color):
    return {
        'fontSize': '28px',
        'color': color,
        'margin': '20px 0',
        'font-weight': '700',
        'textAlign': 'center',
        'font-family': 'Georgia, serif'
    }

def _estilo_contenedor_columnas():
    return {
        'display': 'flex',
        'justify-content': 'center',
        'flex-direction': 'column',
        'align-items': 'center'
    }

def _estilo_tabla():
    return {
        'margin': '0 auto',
        'width': '80%',
        'boxShadow': '0 4px 8px rgba(0,0,0,0.2)',
        'borderRadius': '10px',
        'overflow': 'hidden',
        'backgroundColor': '#ffffff'
    }

def _estilo_datos_tabla():
    return {
        'font-family': 'Georgia, serif',
        'fontSize': '16px',
        'color': '#2c3e50',
        'backgroundColor': '#f9fafb'
    }

def _estilo_encabezado_tabla():
    return {
        'backgroundColor': '#34495e',
        'fontWeight': 'bold',
        'color': '#ffffff',
        'fontSize': '18px',
        'textAlign': 'center'
    }

def _estilo_celdas_tabla():
    return {
        'textAlign': 'center',
        'padding': '10px',
        'border': '1px solid #ddd'
    }

def _estilo_graficos():
    return {
        'border': '1px solid #ddd',
        'borderRadius': '10px',
        'boxShadow': '0 4px 8px rgba(0,0,0,0.2)',
        'padding': '10px',
        'backgroundColor': '#edf2f4'
    }

def _estilo_contenedor_principal():
    return {
        'padding': '40px',
        'backgroundColor': '#f4f4f9',
        'borderRadius': '15px',
        'boxShadow': '0 4px 12px rgba(0,0,0,0.1)'
    }




# Componentes
# Crea el header del Dashboard
def crear_header():
    return html.Header(
        html.H1('Dashboard de Visualización de Ventas', style={
            'textAlign': 'center',
            'color': '#ffffff',
            'padding': '40px 0',
            'backgroundColor': '#3a506b',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'fontSize': '42px',
            'textShadow': '3px 3px 7px rgba(0, 0, 0, 0.4)'
        }),
        style={'boxShadow': '0 4px 12px rgba(0, 0, 0, 0.4)'}
    )

# Métricas Básicas
def crear_pestana_vision_general_metricas(metricas): 
    """
    Crea la sección que muestra las métricas de venta, 
    recibe estas como argumento
    """
    return html.Div([
        html.H3('Métricas Básicas', style={
            'textAlign': 'center',
            'color': '#0b132b',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '32px'
        }),
        html.Div([
            html.P(f"Número total de tiendas: {metricas.get('Número Total de Tiendas', 0)}", style=_estilo_metricas('#1c7293')),
            html.P(f"Número total de productos: {metricas.get('Número Total de Productos', 0)}", style=_estilo_metricas('#16a085')),
            html.P(f"Total de estados: {metricas.get('Total de Estados', 0)}", style=_estilo_metricas('#c0392b')),
        ], style=_estilo_contenedor_columnas())
    ], style={'padding': '40px'})

# Gráficos de Ventas
def crear_pestana_vision_general_graficos(graficos):
    """
    Genera los gráficos de venta que le son pasados como argumentos
    y los muestra en el Dashboard
    """
    return html.Div([
        html.H3('Gráficos de Ventas', style={
            'textAlign': 'center',
            'color': '#0b132b',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '32px'
        }),
        html.Div([
            dcc.Graph(id='grafico_productos_mas_vendidos', figure=graficos.get('grafico_barras')),
            dcc.Graph(id='grafico_ventas_mensuales', figure=graficos.get('grafico_lineas')),
            dcc.Graph(id='grafico_ventas_estados', figure=graficos.get('grafico_estados'))
        ])
    ], style={'padding': '40px'})

# Análisis por Tienda
def crear_pestana_interactividad(dataframe):
    """
    Genera un gráfico de barras junto a un selector dropdown, 
    el selector dropdown marca que tienda se quiere elegir y la gráfica 
    muestra las ventas totales por año
    """
    # Obtener las tiendas únicas para el dropdown
    tiendas = dataframe['store_nbr'].unique()

    default_tienda = 1  # Selecciona la tienda 1 por defecto

    return html.Div([
        html.H3('Análisis de Venta por Tiendas', style={
            'textAlign': 'center',
            'color': '#2c3e50',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '36px'
        }),

        # Dropdown para seleccionar la tienda
        _crear_selector_dropdown('dropdown-tiendas', 'Seleccione la Tienda', tiendas, default_tienda),

        # Gráfico de ventas por año
        html.Div(
            dcc.Graph(id='grafico-ventas-anuales', style=_estilo_graficos()),
            style={'margin-bottom': '40px'}  # Espacio entre la gráfica y la tabla
        ),

        # Llama a la función de crear_tabla_promociones
        crear_tabla_promociones()
    ], style=_estilo_contenedor_principal())

# Tabla de Promociones con Paginación
def crear_tabla_promociones():
    """
    Crea la Tabla de promociones, en el análisis por Tiendas
    Al haber muchos datos, las dividimos en páginas de 10 elemntos como máximo
    """
    return dash_table.DataTable(
        id='tabla-promociones',
        columns=[
            {'name': 'Familia', 'id': 'Familia'},
            {'name': 'Ventas (%)', 'id': 'Ventas'},
            {'name': 'Promociones Activas', 'id': 'Promociones Activas'}
        ],
        page_size=10,
        style_table=_estilo_tabla(),
        style_data=_estilo_datos_tabla(),
        style_header=_estilo_encabezado_tabla(),
        style_cell=_estilo_celdas_tabla(),
        page_action='native'
    )

# Análisis de Estacionalidad
def crear_pestana_estacionalidad(dataframe):
    """
    Crea el Análisis de Estacionalidad junto a dos dropdowns y 3 CheckLists
    Dropdwon 1: Selecciona el año
    Dropdown 2: Selecciona el Estado
    Checklist 1: Muetsra Ventas Diarias
    Checklist 2: Muestra los Productos en Promoción
    Checklist 3: Muestra los Días Festivos
    """
    # Obtener el primer estado y año como valores por defecto
    default_estado = dataframe['state'].unique()[0] if len(dataframe['state'].unique()) > 0 else None
    default_año = dataframe['year'].unique()[0] if len(dataframe['year'].unique()) > 0 else None

    return html.Div([
        html.H3('Análisis de Estacionalidad', style={
            'textAlign': 'center',
            'color': '#2c3e50',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '36px'
        }),
        _crear_selector_dropdown('dropdown-año-estacionalidad', 'Seleccione el Año', dataframe['year'].unique(), default_año),
        _crear_selector_dropdown('dropdown-estado-estacionalidad', 'Seleccione el Estado', dataframe['state'].unique(), default_estado),
        html.Label("Selecciona las variables a mostrar:", style={
            'fontSize': '20px',
            'font-family': 'Georgia, serif',
            'color': '#34495e',
            'margin': '20px 0',
            'textAlign': 'center',
            'display': 'block'
        }),
        dcc.Checklist(
            id='selector-variables',
            options=[
                {'label': 'Ventas Diarias', 'value': 'ventas'},
                {'label': 'Productos en Promoción', 'value': 'promocion'},
                {'label': 'Días Festivos', 'value': 'festivos'}
            ],
            value=['ventas', 'promocion'],  # Variables seleccionadas por defecto
            inline=True,
            style={
                'textAlign': 'center',
                'marginBottom': '20px',
                'fontSize': '18px',
                'font-family': 'Georgia, serif'
            }
        ),
        dcc.Graph(id='grafico-estacionalidad-inicial', style=_estilo_graficos())
    ], style=_estilo_contenedor_principal())

# Análisis de Burbujas
def crear_pestana_burbujas(dataframe):
    """
    Genera en el DashBoard el análisis de burbujas, 
    recibe como argumento un dataframe, en nuestro caso, 
    el creado en la función: def preparar_datos_burbujas(dataframe)
    """
    # Obtener las opciones únicas para estado y año
    estados = dataframe['state'].unique()
    anios = dataframe['year'].unique()

    return html.Div([
        html.H3('Análisis Comparativo Multidimensional', style={
            'textAlign': 'center',
            'color': '#2c3e50',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '36px'
        }),
        html.Div([
            # Dropdown para seleccionar estado
            _crear_selector_dropdown(
                'dropdown-estado-burbujas',
                'Seleccione el Estado',
                estados,
                default=None  # Sin selección por defecto
            ),
            # Dropdown para seleccionar año
            _crear_selector_dropdown(
                'dropdown-periodo-burbujas',
                'Seleccione el Año',
                anios,
                default=None  # Sin selección por defecto
            ),
            # Dropdown para seleccionar agrupación
            _crear_selector_dropdown(
                'dropdown-agrupacion-burbujas',
                'Seleccione Agrupación',
                ['tipo', 'cluster'],
                default='tipo'  # Tipo de tienda por defecto
            )
        ], style={'display': 'flex', 'justify-content': 'space-around', 'gap': '20px'}),
        dcc.Graph(id='grafico-burbujas', style=_estilo_graficos())
    ], style=_estilo_contenedor_principal())

# Pestaña del Heatmap
def crear_pestana_heatmap():
    """
    Crea el HeatMap que identifica Patrones de ventas
    Eje X: Semana del año
    Eje Y: Día de la Semana
    Dropdown 1: Selecciona el año
    Dropdown 2: Selecciona una o más familias
    Dropdown 3: Selecciona el tipo de Normalización
    Checklist 1: Habilita la comparación con otro año
        - Dropdown 1.1: Selecciona el año a comparar
    """
    return html.Div([
        html.H3('Heatmap', style={
            'textAlign': 'center',
            'color': '#2c3e50',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '24px'
        }),
        html.Div([
            # Dropdown para seleccionar año base
            _crear_selector_dropdown(
                id='dropdown-año-heatmap',
                label='Seleccione el Año Base',
                opciones=df['year'].unique(),
                default=df['year'].min()
            ),
            # Dropdown para seleccionar familias
            dcc.Dropdown(
                id='dropdown-familia-heatmap',
                options=[{'label': familia, 'value': familia} for familia in sorted(df['family'].unique())],
                multi=True,
                placeholder='Seleccione una o más familias',
                style={
                    'width': '60%',
                    'margin': '20px auto',
                    'font-family': 'Georgia, serif',
                    'fontSize': '16px'
                }
            ),
            # Dropdown para Normalización
            dcc.Dropdown(
                id='dropdown-normalizacion-heatmap',
                options=[
                    {'label': 'Valores Absolutos', 'value': 'absoluto'},
                    {'label': 'Valores Relativos (%)', 'value': 'relativo'}
                ],
                placeholder='Seleccione el tipo de normalización',
                style={
                    'width': '60%',
                    'margin': '20px auto',
                    'font-family': 'Georgia, serif',
                    'fontSize': '16px'
                }
            ),
            # Checkbox para habilitar comparación
            dcc.Checklist(
                id='checkbox-comparacion-heatmap',
                options=[{'label': 'Habilitar comparación con otro año', 'value': 'comparar'}],
                value=[],
                style={
                    'marginTop': '10px',
                    'fontSize': '16px',
                    'font-family': 'Georgia, serif',
                    'color': '#333',
                    'padding': '10px',
                    'textAlign': 'center'
                }
            ),
            # Dropdown para seleccionar el año de comparación (inicialmente oculto)
            html.Div(
                _crear_selector_dropdown(
                    id='dropdown-comparacion-heatmap',
                    label='Seleccione el Año para Comparar',
                    opciones=df['year'].unique(),
                    default=None
                ),
                id='dropdown-comparacion-container',
                style={'display': 'none'}
            )
        ], style={'marginBottom': '20px', 'textAlign': 'center'}),
        dcc.Graph(
            id='heatmap-ventas',
            style={
                'height': '600px',
                'boxShadow': '0 4px 8px rgba(0,0,0,0.2)',
                'borderRadius': '10px',
                'padding': '10px',
                'backgroundColor': '#edf2f4'
            }
        )
    ], style={
        'padding': '40px',
        'backgroundColor': '#f9fafb',
        'borderRadius': '15px',
        'boxShadow': '0 4px 12px rgba(0,0,0,0.1)',
        'font-family': 'Georgia, serif'
    })

# Crear la pestaña de Documentación de Diseño
def crear_pestana_documentacion():
    """
    Crea una pestaña que contiene la documentación de las decisiones de diseño
    y análisis del dashboard.
    """
    contenido = [
        html.H3('Documentación de Diseño y Análisis', style={
            'textAlign': 'center',
            'color': '#2c3e50',
            'font-family': 'Georgia, serif',
            'font-weight': 'bold',
            'margin-bottom': '30px',
            'fontSize': '36px'
        }),
        html.Div([
            html.H4('Decisiones de Diseño:', style={
                'color': '#34495e',
                'font-family': 'Georgia, serif',
                'margin-bottom': '10px',
                'fontSize': '24px'
            }),
            html.P('1. Estructura del Dashboard:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('Se ha organizado el contenido en pestañas y subpestañas para facilitar la navegación y permitir un acceso intuitivo a diferentes niveles de análisis.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.P('2. Estilo Visual:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.Ul([
                html.Li('Se han elegido colores neutros para el fondo, como blanco suave y gris claro, para minimizar las distracciones visuales.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
                html.Li('Para los gráficos se han usado colores vivos para destacar la información importante, estos complementan bien con los colores neutros del fondo.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
            ], style={'padding-left': '20px'}),
            html.P('3. Interactividad:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('Los gráficos y tablas se han diseñado para ser dinámicos y actualizables en tiempo real, ofreciendo una experiencia interactiva al usuario.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.H4('Análisis:', style={
                'color': '#34495e',
                'font-family': 'Georgia, serif',
                'margin-bottom': '10px',
                'fontSize': '24px'
            }),
            html.P('1. Métricas Básicas:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('Se han elegido las métricas clave (número de tiendas, productos y estados) para ofrecer una visión general clara del negocio. Cada métrica se ha destacado con un color específico (azul, verde y rojo) para facilitar su identificación.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.P('2. Gráficos de ventas:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('Los gráficos incluyen análisis de ventas por producto, mes y estado, permitiendo identificar patrones y tendencias.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.Ul([
                html.Li([html.Span("Gráficos de Barras (Venta por producto y estado):", style={'color': '#1c7293', 'fontWeight': 'bold'}),'Los gráficos tienen un borde sutil y están en color verde azulado para que sean llamativos y fáciles de identificar.'], style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
                html.Li([html.Span("Gráfico de Líneas (Venta por mes):", style={'color': '#1c7293', 'fontWeight': 'bold'}),' Utiliza un fondo cuadriculado y un color rojo brillante. Este diseño se eligió porque la cuadriculación ayuda a interpretar mejor las tendencias, y el color rojo diferencia claramente este gráfico de los demás en la pestaña.'], style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
            ], style={'padding-left': '20px'}),

            html.P('3. Análisis de Venta por Tiendas:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('En esta pestaña se presentan las ventas anuales de cada tienda mediante un gráfico y una tabla. La tabla incluye las diferentes familias de productos, su porcentaje de contribución a las ventas de la tienda seleccionada y el número de promociones activas para cada familia.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.Ul([
                html.Li([html.Span("Ventas Anuales por Tienda:", style={'color': '#1c7293', 'fontWeight': 'bold'}),' Este gráfico de barras utiliza el mismo formato que los gráficos anteriores y muestra las ventas anuales de la tienda seleccionada. La selección de la tienda se realiza mediante un dropdown, y el gráfico se actualiza automáticamente al cambiar la selección.'], style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
                html.Li([html.Span("Tabla de Promociones:", style={'color': '#1c7293', 'fontWeight': 'bold'}),' La tabla clasifica los productos por familias en orden alfabético, mostrando el porcentaje de las ventas totales que representan en la tienda seleccionada y el número de promociones activas para cada familia. Los encabezados están en azul oscuro, mientras que el resto de la tabla utiliza un fondo blanco claro, ya que no necesita destacar visualmente debido a la cantidad de información presentada, la cual es más adecuada para análisis detallados. Para facilitar la navegación, la tabla incluye una paginación con un máximo de 10 filas por página.'], style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
            ], style={'padding-left': '20px'}),

            html.P('4. Análisis Avanzado:', style={
                'fontSize': '18px',
                'fontWeight': 'bold',
                'lineHeight': '1.6',
                'textAlign': 'justify'
            }),
            html.P('En esta pestaña hay 3 subpestañas con distintos análisis avanzados y profundos.', style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '20px'
            }),
            html.Ul([
                html.Li([html.Span("Análisis de Estacionalidad:", style={'color': '#1c7293', 'fontWeight': 'bold'}),' Este gráfico muestra las ventas diarias, el número de productos en promoción y los días festivos a lo largo del tiempo, con la posibilidad de filtrar los datos por estado. El formato usado permite identificar las distintas variables con facilidad. Algunas de las características implementadas en este gráfico son:'], style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '40px'
                }),
                html.Ul([
                    html.Li('Eje Y1: Representa las ventas diarias en miles (K).', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Eje Y2: Representa el número de productos en promoción (en unidades), usando un doble eje debido a las diferentes escalas de magnitud entre ambas variables.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Eje X: Muestra la fecha dentro del año seleccionado.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Dropdwon 1: Permite seleccionar el año.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Dropdown 2: Permite seleccionar el estado.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Checklists: Ofrecen la opción de elegir qué variables visualizar (ventas diarias, número de productos en promoción, días festivos).', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Rangeslider: Facilita la ampliación de zonas específicas en la línea de tiempo para un análisis más detallado.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Gráfico Interactivo: Incluye funcionalidades como zoom para analizar detalles específicos, la opción de descargarlo como PNG, restablecer los ejes a su configuración original y seleccionar rápidamente rangos de tiempo predefinidos (1 mes, 6 meses o todo el año) para facilitar el análisis.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Leyenda:', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Ul([
                        html.Li('Ventas diarias se representan con una línea verde azulada.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                        html.Li('El número de productos en promoción se muestra con una línea de color rojo claro.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                        html.Li('Los días festivos están marcados con puntos de color rojo intenso en las fechas correspondientes.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                    ], style={'padding-left': '20px'})
                ], style={'padding-left': '20px'}),
            ], style={'padding-left': '20px'}),

            html.Li([html.Span("Análisis Comparativo (Gráfico de burbujas):", style={'color': '#1c7293', 'fontWeight': 'bold'}),' Este gráfico está diseñado para resaltar las características clave de cada burbuja mediante un formato que contrasta con el fondo, lo que facilita su interpretación. Las implementaciones son las siguientes:'], style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '40px'
            }),
            html.Ul([
                html.Li('Eje Y: Representa el porcentaje de productos en promoción.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Eje X: Representa las ventas Promedio.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Tamaño de Burbuja: Indica el número de transacciones realizadas.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Dropdown 1: Permite seleccionar el estado; si no se selecciona, se representan todos.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Dropdown 2: Permite seleccionar el año; si no se selecciona, se incluyen todos.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Dropdown 3: Permite agrupar por tipo de tienda o cluster (es obligatorio seleccionar uno de ellos):', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Ul([
                    html.Li('Tipo de tienda: Las burbujas se colorean según el tipo de tienda.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '80px'
                    }),
                    html.Li('Cluster: Las burbujas se colorean según el cluster al que pertenecen.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '80px'
                    }),
                ], style={'padding-left': '20px'}),
                html.Li('Grid: Utiliza una cuadrícula muy tenue, casi imperceptible, para evitar distracciones visuales.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Gráfico Interactivo: Incluye funcionalidades como zoom para analizar detalles específicos (zoom regular, por box y por lasso), la opción de descargarlo como PNG.', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Li('Leyenda:', style={
                    'fontSize': '18px',
                    'lineHeight': '1.6',
                    'textAlign': 'justify',
                    'marginLeft': '60px'
                }),
                html.Ul([
                    html.Li('Agrupado por tipo de tienda: Muestra los colores asociados a cada tipo de tienda. Se pueden excluir tipos del gráfico con un solo clic, o aislar un tipo con doble clic.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '80px'
                    }),
                    html.Li('Agrupado por cluster: Muestra una barra de color (colorbar) donde la escala de colores representa los clusters en las burbujas.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '80px'
                    }),
                ], style={'padding-left': '20px'}),
            ], style={'padding-left': '20px'}),
            
            html.Li([html.Span("Patrones de Venta (Heatmap):", style={'color': '#1c7293', 'fontWeight': 'bold'}),' Este gráfico muestra los patrones de ventas en un formato de mapa de calor, lo que permite identificar rápidamente tendencias en función de los días de la semana y las semanas del año. Las implementaciones son las siguientes:'], style={
                'fontSize': '18px',
                'lineHeight': '1.6',
                'textAlign': 'justify',
                'marginLeft': '40px'
            }),
                html.Ul([
                    html.Li('Eje Y: Representa los días de la semana.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Eje X: Representa las semanas del año.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Colores: La intensidad del color refleja las ventas (puede ser en valores absolutos o relativos según la normalización seleccionada).', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Dropdown 1: Permite seleccionar el año base. Hay que seleccionar uno.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Dropdown 2: Permite seleccionar una o más familias de productos; si no se selecciona ninguna, se incluyen todas.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Dropdown 3: Permite seleccionar el tipo de normalización:', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Ul([
                        html.Li('Valores Absolutos: Muestra las ventas totales.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                        html.Li('Valores Relativos: Muestra el porcentaje que representa cada celda en su respectiva fila.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                    ], style={'padding-left': '20px'}),
                    html.Li('Checkbox Comparación: Habilita la opción de comparar el año base con otro año seleccionado.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Ul([
                        html.Li('Dropdown Comparativo: Permite seleccionar un año adicional para comparar patrones (solo si se habilita la opción de comparación).', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                    ], style={'padding-left': '20px'}),
                    html.Li('Gráfico Comparativo:', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Ul([
                        html.Li('Si la comparación está habilitada, se genera un segundo heatmap donde los colores representan las diferencias entre los dos años.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                        html.Li('Los colores se escalan entre rojo y azul para mostrar aumentos y disminuciones respectivamente.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                    ], style={'padding-left': '20px'}),
                    html.Li('Grid: La cuadrícula es ligera para evitar distracciones y resaltar los patrones del mapa de calor.', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Li('Leyenda:', style={
                        'fontSize': '18px',
                        'lineHeight': '1.6',
                        'textAlign': 'justify',
                        'marginLeft': '60px'
                    }),
                    html.Ul([
                        html.Li('En el año base, los colores del mapa reflejan la intensidad de ventas en función de la normalización seleccionada.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                        html.Li('En el modo comparativo, los colores indican diferencias entre el año base y el año comparado (rojo para disminuciones y azul para aumentos). También en función de la normalización seleccionada.', style={
                            'fontSize': '18px',
                            'lineHeight': '1.6',
                            'textAlign': 'justify',
                            'marginLeft': '80px'
                        }),
                    ], style={'padding-left': '20px'}),
                ], style={'padding-left': '20px'}),



        ], style={'padding': '20px'})



    ]

    return html.Div(contenido, style=_estilo_contenedor_principal())




# Callbacks
#Función de Callbacks
def registrar_callbacks(app, dataframe):
    """
    Registra todos los callbacks de interactividad para la aplicación.
    """

    # Callback para actualizar el gráfico de ventas anuales y la tabla de promociones
    @app.callback(
        [
            Output('grafico-ventas-anuales', 'figure'),
            Output('tabla-promociones', 'data')
        ],
        [Input('dropdown-tiendas', 'value')]
    )
    def actualizar_componentes(tienda_seleccionada):
        """
        Actualiza el gráfico de ventas anuales y la tabla de promociones según los inputs
        Tiene como argumento la tienda seleccionada en el dropdwon
        """
        # Validar entrada
        if tienda_seleccionada is None:
            return go.Figure(), []

        # Filtrar datos para la tienda seleccionada
        df_tienda = dataframe[dataframe['store_nbr'] == tienda_seleccionada]

        # Agrupar ventas anuales
        ventas_anuales = df_tienda.groupby('year')['sales'].sum().reset_index()

        # Crear gráfico de ventas anuales
        figura_ventas_anuales = go.Figure(
            data=[
                go.Bar(
                    x=ventas_anuales['year'],
                    y=ventas_anuales['sales'],
                    marker=dict(color='#5bc0be', line=dict(width=3, color='#0b132b'))
                )
            ],
            layout=go.Layout(
                title='Ventas Anuales por Tienda',
                xaxis={'title': 'Año'},
                yaxis={'title': 'Ventas Totales'},
                plot_bgcolor='#edf2f4',
                paper_bgcolor='#f9fafb',
                showlegend=False
            )
        )

        # Preparar tabla de promociones
        total_ventas_tienda = df_tienda['sales'].sum()
        promociones_activas = df_tienda[df_tienda['onpromotion'] > 0]
        resumen = promociones_activas.groupby('family').agg({'sales': 'sum', 'onpromotion': 'sum'}).reset_index()
        if not resumen.empty:
            resumen['Ventas'] = (resumen['sales'] / total_ventas_tienda * 100).round(2)
            resumen.rename(columns={'family': 'Familia', 'onpromotion': 'Promociones Activas'}, inplace=True)
            data_promociones = resumen.to_dict('records')
        else:
            data_promociones = []

        return figura_ventas_anuales, data_promociones

    # Callback para actualizar el gráfico de Estacionalidad
    @app.callback(
        Output('grafico-estacionalidad-inicial', 'figure'),
        [
            Input('dropdown-año-estacionalidad', 'value'),
            Input('dropdown-estado-estacionalidad', 'value'),
            Input('selector-variables', 'value')  
        ]
    )
    def actualizar_grafico_estacionalidad(año, estado, variables_seleccionadas):
        """
        Actualiza el gráfico de estacionalidad segun los inputs
        Tiene como arguments el año seleccionado, el estado seleccionado, y los checklists marcados
        """
        # Validar Entradas
        if año is None or estado is None:
            return go.Figure(
                layout=go.Layout(
                    title='Seleccione un año y un estado',
                    xaxis={'title': 'Fecha'},
                    yaxis={'title': 'Ventas'}
                )
            )

        # Filtrar datos por año y estado
        df_filtrado = dataframe.query("year == @año and state == @estado")

        # Verificar si el filtrado tiene datos
        if df_filtrado.empty:
            return go.Figure(
                layout=go.Layout(
                    title=f'Sin datos disponibles para {estado} en {año}',
                    xaxis={'title': 'Fecha'},
                    yaxis={'title': 'Ventas'}
                )
            )

        # Generar rango de fechas completas para el año seleccionado
        fechas_completas = pd.date_range(
            start=f"{año}-01-01",
            end=f"{año}-12-31"
        )

        # Rellenar fechas faltantes para ventas diarias
        ventas_diarias = (
            df_filtrado.groupby('date', as_index=False)['sales']
            .sum()
            .set_index('date')
            .reindex(fechas_completas, fill_value=0)
            .reset_index()
            .rename(columns={'index': 'date'})
        )

        # Rellenar fechas faltantes para productos en promoción
        productos_promocion = (
            df_filtrado.groupby('date', as_index=False)['onpromotion']
            .sum()
            .set_index('date')
            .reindex(fechas_completas, fill_value=0)
            .reset_index()
            .rename(columns={'index': 'date'})
        )

        # Filtrar y limitar días festivos al rango del año seleccionado
        df_festivos = (
            df_filtrado.query("holiday_type == 'Holiday'")
            .groupby('date', as_index=False)['sales']
            .sum()
        )
        df_festivos = df_festivos[
            (df_festivos['date'] >= f"{año}-01-01") &
            (df_festivos['date'] <= f"{año}-12-31")
        ]

        # Crear el gráfico con trazas dinámicas
        figura = go.Figure()

        # Mostrar/ocultar Ventas Diarias
        if 'ventas' in variables_seleccionadas:
            figura.add_trace(
                go.Scatter(
                    x=ventas_diarias['date'],
                    y=ventas_diarias['sales'] / 1000,  # Dividir entre 1,000
                    mode='lines',
                    line=dict(color='#5bc0be', width=2),
                    name='Ventas Diarias',
                    yaxis='y1',
                    hovertemplate='Fecha: %{x|%d-%b-%Y}<br>Ventas: %{y:.1f} K<extra></extra>'
                )
            )

        # Mostrar/ocultar Productos en Promoción
        if 'promocion' in variables_seleccionadas:
            figura.add_trace(
                go.Scatter(
                    x=productos_promocion['date'],
                    y=productos_promocion['onpromotion'],
                    mode='lines',
                    line=dict(color='#ffb3b3', width=1),
                    name='Productos en Promoción',
                    yaxis='y2',
                    hovertemplate='Fecha: %{x|%d-%b-%Y}<br>Promociones: %{y:,.0f}<extra></extra>'
                )
            )

        # Mostrar/ocultar Días Festivos (dentro del rango del año seleccionado)
        if 'festivos' in variables_seleccionadas and not df_festivos.empty:
            figura.add_trace(
                go.Scatter(
                    x=df_festivos['date'],
                    y=df_festivos['sales'] / 1000,  
                    mode='markers',
                    marker=dict(size=8, color='#d62728', symbol='circle'),
                    name='Días Festivos',
                    hovertemplate='Ventas: %{y:.1f} K<br>Fecha: %{x}<extra></extra>'
                )
            )

        # Configuración del diseño del gráfico
        figura.update_layout(
            title=f'Ventas Diarias y Productos en Promoción en {estado} ({año})',
            xaxis={
                'title': 'Fecha',
                'rangeselector': {
                    'buttons': [
                        {'count': 1, 'label': '1m', 'step': 'month', 'stepmode': 'backward'},
                        {'count': 6, 'label': '6m', 'step': 'month', 'stepmode': 'backward'},
                        {'step': 'all', 'label': 'Todo'}
                    ]
                },
                'rangeslider': {'visible': True},
                'range': [f"{año}-01-01", f"{año}-12-31"]  # Limitar la vista al año seleccionado
            },
            yaxis={
                'title': 'Ventas Totales (K)',
                'showgrid': True,
                'tickformat': ',.0f',
                'ticksuffix': 'K'
            },
            yaxis2={
                'title': 'Productos en Promoción',
                'overlaying': 'y',
                'side': 'right',
                'showgrid': False
            },
            legend={
                'x': 0.8,
                'y': 1.1,
                'bgcolor': 'rgba(255,255,255,0.7)',
                'bordercolor': 'rgba(0,0,0,0.2)',
                'borderwidth': 1
            },
            plot_bgcolor='#edf2f4',
            paper_bgcolor='#f9fafb',
            hovermode='x unified'
        )

        return figura

    #Callback para actualizar el gráfico de Burbujas
    @app.callback(
        Output('grafico-burbujas', 'figure'),
        [
            Input('dropdown-estado-burbujas', 'value'),
            Input('dropdown-periodo-burbujas', 'value'),
            Input('dropdown-agrupacion-burbujas', 'value')  
        ]
    )
    def actualizar_grafico_burbujas(estado, periodo, agrupacion):
        """
        Actualiza el gráfico de burbujas según los filtros seleccionados.
        Si no se seleccionan estado o año, se incluyen todos.
        Tiene como argumentos el estado seleccionado, el año, y el tipo de agrupación
        """
        # Filtrar datos
        df_filtrado = dataframe.copy()
        if estado:
            df_filtrado = df_filtrado[df_filtrado['state'] == estado]
        if periodo:
            df_filtrado = df_filtrado[df_filtrado['year'] == int(periodo)]

        # Validar que el dataframe no esté vacío después del filtrado
        if df_filtrado.empty:
            return go.Figure(layout={
                'title': 'Sin datos disponibles',
                'xaxis': {'visible': False},
                'yaxis': {'visible': False},
                'annotations': [
                    {
                        'text': 'No hay datos disponibles para los filtros seleccionados.',
                        'xref': 'paper',
                        'yref': 'paper',
                        'showarrow': False,
                        'font': {'size': 16, 'color': '#6c757d'}
                    }
                ],
                'plot_bgcolor': '#f8f9fa',
                'paper_bgcolor': '#f9fafb'
            })

        # Agrupar datos
        try:
            if agrupacion == 'tipo':
                df_agrupado = df_filtrado.groupby(['store_type', 'store_nbr']).agg({
                    'sales': 'mean',
                    'onpromotion': lambda x: (x.sum() / df_filtrado['onpromotion'].sum()) * 100,
                    'transactions': 'sum',
                }).reset_index()
                color_col = 'store_type'
            elif agrupacion == 'cluster':
                df_agrupado = df_filtrado.groupby(['cluster', 'store_nbr']).agg({
                    'sales': 'mean',
                    'onpromotion': lambda x: (x.sum() / df_filtrado['onpromotion'].sum()) * 100,
                    'transactions': 'sum',
                }).reset_index()
                color_col = 'cluster'
            else:
                return go.Figure(layout={'title': 'Agrupación no válida'})
        except KeyError as e:
            return go.Figure(layout={'title': f'Error en la agrupación: {e}'})

        # Crear el gráfico
        figura = px.scatter(
            df_agrupado,
            x='sales',
            y='onpromotion',
            size='transactions',
            color=color_col,
            hover_data={
                'sales': ':.2f',
                'onpromotion': ':.2f',
                'transactions': True
            },
            labels={
                'sales': 'Ventas Promedio',
                'onpromotion': '% Promoción',
                'transactions': 'Transacciones',
                'store_type': 'Tipo de Tienda',
                'cluster': 'Cluster'
            },
            title='Análisis Comparativo Multidimensional'
        )

        figura.update_layout(
            xaxis=dict(title='Ventas Promedio'),
            yaxis=dict(title='% Productos en Promoción'),
            plot_bgcolor='#f8f9fa',
            paper_bgcolor='#f9fafb',
            hovermode='closest'
        )

        return figura

    #Callback HeatMap
    @app.callback(
        Output('heatmap-ventas', 'figure'),
        [
            Input('dropdown-año-heatmap', 'value'),
            Input('dropdown-familia-heatmap', 'value'),
            Input('checkbox-comparacion-heatmap', 'value'),
            Input('dropdown-comparacion-heatmap', 'value'),
            Input('dropdown-normalizacion-heatmap', 'value') 
        ]
    )
    def actualizar_heatmap(año_base, familias_seleccionadas, comparar, año_comparacion, tipo_normalizacion):
        """
        Actualiza el Hetmap según los filtros seleccionados.
        Se deben seleccionar como mínimo el año y el tipo de normalización
        Tiene como argumentos el año base, una o más familias, el tipo de normalización, si se compara con otro
        periodo, y en el caso en el que si, el año a comparar
        """
        # Validar el tipo de normalización
        if tipo_normalizacion is None:
            return go.Figure(layout={
                'title': 'Seleccione un tipo de normalización para visualizar el heatmap',
                'xaxis': {'visible': False},
                'yaxis': {'visible': False},
                'annotations': [
                    {
                        'text': 'Debe seleccionar un tipo de normalización (absoluto o relativo).',
                        'xref': 'paper',
                        'yref': 'paper',
                        'showarrow': False,
                        'font': {'size': 16, 'color': '#d62728'}
                    }
                ]
            })

        # Filtrar datos del año base
        df_base = df[df['year'] == año_base]
        if familias_seleccionadas:
            df_base = df_base[df_base['family'].isin(familias_seleccionadas)]

        # Preparar datos del año base
        pivot_base = preparar_datos_heatmap(df_base)

        # Aplicar normalización
        if tipo_normalizacion == 'relativo':
            pivot_base = (pivot_base.div(pivot_base.sum(axis=1), axis=0) * 100).fillna(0)

        # Crear la figura base
        figura = go.Figure(
            data=go.Heatmap(
                z=pivot_base.values,
                x=pivot_base.columns,
                y=pivot_base.index,
                colorscale='Viridis',
                colorbar=dict(
                    title='Ventas Totales' if tipo_normalizacion == 'absoluto' else 'Porcentaje (%)',
                    ticksuffix='' if tipo_normalizacion == 'absoluto' else '%'
                )
            )
        )

        # Si la comparación está habilitada
        if 'comparar' in comparar and año_comparacion:
            df_comparacion = df[df['year'] == año_comparacion]
            if familias_seleccionadas:
                df_comparacion = df_comparacion[df_comparacion['family'].isin(familias_seleccionadas)]

            pivot_comparacion = preparar_datos_heatmap(df_comparacion)
            if tipo_normalizacion == 'relativo':
                pivot_comparacion = (pivot_comparacion.div(pivot_comparacion.sum(axis=1), axis=0) * 100).fillna(0)

            # Calcular la diferencia
            diferencia = pivot_base - pivot_comparacion

            figura.add_trace(
                go.Heatmap(
                    z=diferencia.values,
                    x=diferencia.columns,
                    y=diferencia.index,
                    colorscale='RdBu',
                    zmid=0,  
                    colorbar=dict(
                        title='Diferencia',
                        ticksuffix='' if tipo_normalizacion == 'absoluto' else '%'
                    )
                )
            )

            # Actualizar rango de color para diferencias
            cmin = diferencia.min().min()
            cmax = diferencia.max().max()
            figura.update_traces(
                selector=dict(type='heatmap'),
                zmin=cmin,
                zmax=cmax
            )
        else:
            # Actualizar rango de color para el año base
            cmin = pivot_base.min().min()
            cmax = pivot_base.max().max()
            figura.update_traces(
                selector=dict(type='heatmap'),
                zmin=cmin,
                zmax=cmax
            )

        # Configurar el layout
        figura.update_layout(
            title=f'Heatmap de Ventas: Año {año_base}' + (f' vs {año_comparacion}' if 'comparar' in comparar else ''),
            xaxis=dict(
                title='Semana del Año',
                showgrid=False,
                tickmode='linear',
                dtick=10  # Mostrar ticks cada 10 semanas
            ),
            yaxis=dict(
                title='Día de la Semana',
                showgrid=True
            ),
            plot_bgcolor='#edf2f4',
            paper_bgcolor='#f9fafb',
            margin=dict(l=40, r=40, t=60, b=40)
        )

        return figura

    #Callback para Dropdown Comparacion
    @app.callback(
        Output('dropdown-comparacion-container', 'style'),
        [Input('checkbox-comparacion-heatmap', 'value')]
    )
    def mostrar_dropdown_comparacion(comparar):
        """
        Controla la visibilidad del dropdown de comparación en el Heatmap
        Si 'comparar' contiene el valor 'comparar', el dropdown se muestra.
        """
        if 'comparar' in comparar:
            return {'display': 'block', 'marginTop': '20px'}
        return {'display': 'none'}




# App
# Calcular las métricas y generar gráficos
metricas = calcular_metricas_basicas(df)
graficos = generar_graficos_basicos(df)

# Inicializar la aplicación Dash
app = Dash(__name__, suppress_callback_exceptions=True)

# Definir el layout del dashboard
app.layout = html.Div([
    # Header del Dashboard
    html.Header(
        crear_header()
    ),
    # Tabs principales
    dcc.Tabs([
        # Pestaña de Visión General
        dcc.Tab(label='Visión General', children=[
            html.Div([
                dcc.Tabs([
                    #Subpestaña de Métricas Básicas
                    dcc.Tab(label='Métricas Básicas', children=crear_pestana_vision_general_metricas(metricas)),
                    #Subpestaña de Gráficos de Ventas
                    dcc.Tab(label='Gráficos de Ventas', children=crear_pestana_vision_general_graficos(graficos))
                ])
            ])
        ]),
        # Pestaña de Análisis de Venta por Tiendas
        dcc.Tab(label='Análisis de Venta por Tiendas', children=crear_pestana_interactividad(df)),
        # Pestaña de Análisis Avanzado
        dcc.Tab(label='Análisis Avanzado', children=[
            dcc.Tabs([
                # Subpestaña de Análisis de Estacionalidad
                dcc.Tab(label='Análisis de Estacionalidad', children=crear_pestana_estacionalidad(df)),
                # Subpestaña de Análisis Comparativo Multidimensional (Gráfico de Burbujas)
                dcc.Tab(label='Análisis Comparativo', children=crear_pestana_burbujas(df)),
                # Subpestaña del Heatmap
                dcc.Tab(label='Patrones de Ventas: Heatmap', children=crear_pestana_heatmap())
            ])
        ]),
        # Pestaña de Documentación
        dcc.Tab(label='Documentación de Diseño', children=crear_pestana_documentacion())
    ]),
    # Footer con el nombre
    html.Div(
        'Hugo Raggini Paternain',
        style={
            'position': 'fixed',
            'bottom': '10px',
            'right': '10px',
            'fontSize': '14px',
            'font-family': 'Georgia, serif',
            'color': '#34495e',
            'opacity': '0.7'
        }
    )
], style={
    'font-family': 'Georgia, serif',
    'backgroundColor': '#eaeaea',
    'padding': '20px'
})

# Registrar los callbacks
registrar_callbacks(app, df)

# Ejecutar el servidor
if __name__ == '__main__':
    host = '127.0.0.1'
    port = 8060
    print(f'\nDashboard disponible en: http://{host}:{port}\n')
    app.run_server(debug=True, host=host, port=port)
