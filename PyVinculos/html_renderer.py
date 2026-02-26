from typing import Dict, Any, Optional

from pyparsing import htmlComment

ICON_EDIT_URL = "icons/new_icon.png"

def generar_html_cytoscape(
    elements_json: str,
    icono_imei: str,
    icono_numero: str,
    iconos_por_nodo: Optional[Dict[str, str]] = None
) -> str:
    """
    Genera el código HTML completo con la plantilla de Cytoscape.
    AHORA: Muestra el contador de relaciones en las aristas.
    """
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <title>Reporte IMEI - Visualización de Vinculaciones</title>
    <script src="https://unpkg.com/cytoscape/dist/cytoscape.min.js"></script>
    <script src="https://unpkg.com/cytoscape-automove/cytoscape-automove.js"></script>
    <style>
        body {{ 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            margin: 0; 
            padding: 0; 
            background-color: #f7f7f7; 
            overflow: hidden; 
        }}
        
        #topbar {{ 
            margin-bottom: 8px; 
            display: flex; 
            justify-content: center;
            align-items: center;
            padding: 12px 20px; 
            border-bottom: 2px solid #e0e0e0; 
            background-color: #ffffff;
            position: relative; 
        }}
        
        #cy {{
            width: 100%;
            height: 750px;
            border: 1px solid #dcdcdc;
            position: relative;
            background-color: #ffffff; 
        }}
        
        #searchBox {{
            padding: 10px 15px; 
            border: 1px solid #007bff; 
            border-radius: 25px; 
            margin: 0 40px; 
            width: 450px; 
            font-size: 15px;
            transition: all 0.3s;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }}
        
        #searchBox:focus {{
            border-color: #0056b3; 
            box-shadow: 0 0 8px rgba(0, 123, 255, 0.3);
            outline: none;
        }}
        
        #controls, #legend {{
            position: absolute;
            top: 50%; 
            transform: translateY(-50%);
            white-space: nowrap; 
        }}
        
        #controls {{
            left: 20px; 
        }}
        
        #legend {{
            right: 20px; 
            max-width: 300px;
            text-align: right;
            font-size: 13px;
            color: #555;
        }}
        
        #controls button {{
            background-color: #007bff;
            color: white;
            border: none;
            padding: 8px 15px;
            margin-left: 10px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 13px;
            transition: background-color 0.3s;
        }}
        
        #controls button:hover {{
            background-color: #0056b3;
        }}

        #infoBoxContainer {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }}
        
        .infoBox-class {{
            position: absolute !important;
            background: #fff;
            border: 2px solid #007bff;
            border-radius: 8px;
            padding: 15px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            z-index: 100;
            pointer-events: auto;
            min-width: 250px;
            max-width: 600px;
            width: auto !important;
            height: auto !important;
            font-size: 13px;
            line-height: 1.4;
        }}
        
        .infoBox-class h3 {{
            margin: 0 0 10px 0;
            padding-right: 25px; 
            font-size: 16px;
            color: #007bff;
            cursor: move; 
            user-select: none; 
            border-bottom: 1px solid #e0e0e0;
            padding-bottom: 8px;
        }}
        
        .infoBox-class .content {{
            margin: 10px 0;
        }}
        
        .infoBox-class .stats {{
            background: #f8f9fa;
            padding: 8px;
            border-radius: 4px;
            margin-bottom: 10px;
        }}
        
        .infoBox-class ul {{
            margin: 5px 0;
            padding-left: 20px;
            list-style-type: square;
            overflow-y: auto;
            max-height: 200px; 
        }}
        
        .infoBox-class li {{
            margin-bottom: 5px;
            white-space: nowrap; 
        }}
        
        .infoBox-class .close {{
            cursor: pointer;
            color: #888;
            position: absolute;
            top: 10px;
            right: 10px;
            font-size: 18px;
            font-weight: bold;
            z-index: 101;
        }}
        
        .infoBox-class .close:hover {{
            color: #ff0000;
        }}

        #contextMenu {{
            position: absolute; 
            background: #fff; 
            border: 1px solid #ccc; 
            border-radius: 6px; 
            box-shadow: 0 6px 16px rgba(0,0,0,0.2); 
            z-index: 1000; 
            display: none; 
            min-width: 220px; 
            padding: 5px 0;
            pointer-events: auto;
        }}
        
        #contextMenu button {{
            display: flex; 
            align-items: center; 
            width: 100%; 
            padding: 10px 15px; 
            text-align: left;
            background: none; 
            border: none; 
            cursor: pointer; 
            font-size: 14px; 
            color: #333;
        }}
        
        #contextMenu button::before {{
            content: url('{ICON_EDIT_URL}'); 
            width: 16px; 
            height: 16px; 
            margin-right: 10px;
            display: inline-block;
        }}
        
        #contextMenu button:hover {{ 
            background: #e9ecef; 
        }}

        #stats {{
            position: fixed;
            bottom: 20px;
            left: 20px;
            background: rgba(255, 255, 255, 0.9);
            padding: 10px 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            font-size: 12px;
            z-index: 1000;
            pointer-events: none;
        }}
        
        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: bold;
            margin-left: 5px;
        }}
        
        .badge-primary {{
            background: #007bff;
            color: white;
        }}
        
        .badge-success {{
            background: #28a745;
            color: white;
        }}
        
        .badge-warning {{
            background: #ffc107;
            color: #212529;
        }}
    </style>
</head>
<body>

<div id="topbar">
    <div id="controls">
        <button id="toggleAutomove">Desactivar movimiento en grupo</button>
        <button id="reLayout">Reaplicar layout</button>
        <button id="clearAllInfoBoxes">Limpiar todos los cuadros</button>
    </div>
    
    <input type="text" id="searchBox" placeholder="Buscar por IMEI o N° de Servicio..." />

    <div id="legend">
        - <strong>Clic derecho</strong>: Asignar Ícono<br>
        - <strong>Doble clic</strong> en arista: Ver detalles de vinculación<br>
        - <strong>Doble clic</strong> en nodo: Ver estadísticas
    </div>
</div>

<div id="cy"></div>
<div id="infoBoxContainer"></div>
<div id="contextMenu">
    <button id="assignIcon">Asignar Ícono</button>
</div>
<div id="stats">
    Cargando estadísticas...
</div>

<script>
var cytoscapeElements = {elements_json};

document.addEventListener('DOMContentLoaded', function() {{
    var cy = cytoscape({{
        container: document.getElementById('cy'),
        elements: cytoscapeElements,
        style: [
            {{
                selector: 'node',
                style: {{
                    'label': 'data(label)',
                    'text-valign': 'bottom',
                    'text-halign': 'center',
                    'text-margin-y': 5, 
                    'color': '#333',
                    'font-size': 13,
                    'background-color': '#f0f0f0',
                    'background-fit': 'cover',
                    'border-color': '#ffffff', 
                    'border-width': 2,
                    'width': 50, 
                    'height': 50,
                    'display': 'element'
                }}
            }},
            {{
                selector: '.numero',
                style: {{
                    'background-color': '#FFA07A', 
                    'background-image': '{icono_numero}',
                    'shape': 'ellipse'
                }}
            }},
            {{
                selector: '.imei',
                style: {{
                    'background-color': '#87CEFA', 
                    'background-image': '{icono_imei}',
                    'shape': 'ellipse'
                }}
            }},
            {{
                selector: 'edge',
                style: {{
                    'width': 'mapData(contador, 1, 10, 1, 5)',  // Ancho según cantidad
                    'line-color': '#666666',
                    'opacity': 0.8, 
                    'curve-style': 'bezier',
                    'target-arrow-shape': 'triangle',
                    'target-arrow-color': '#666666',
                    'arrow-scale': 1,
                    'label': 'data(label)',  // Mostrar el contador
                    'font-size': 10,
                    'text-background-color': '#ffffff',
                    'text-background-opacity': 1,
                    'text-background-padding': '2px',
                    'text-border-color': '#666666',
                    'text-border-width': 1,
                    'text-border-opacity': 0.5,
                    'color': '#333333'
                }}
            }},
            {{
                selector: '.highlight',
                style: {{
                    'border-width': 4,
                    'border-color': '#00FFFF', 
                    'background-color': '#FFFACD', 
                    'transition-property': 'border-width, border-color, background-color',
                    'transition-duration': '0.4s'
                }}
            }},
            {{
                selector: '.edge-highlight',
                style: {{
                    'width': 5,
                    'line-color': '#FF4444',
                    'target-arrow-color': '#FF4444',
                    'opacity': 1,
                    'z-index': 999
                }}
            }}
        ],
        layout: {{
            name: 'cose', 
            animate: true,
            padding: 80,
            gravity: 1,
            edgeElasticity: 0.1,
            nodeRepulsion: 30000 
        }},
        wheelSensitivity: 2.01 
    }});

    // ============ ESTADÍSTICAS - CORREGIDO ============
    setTimeout(function() {{
        try {{
            var totalNodos = cy.nodes().length;
            var totalEdges = cy.edges().length;
            var totalIMEI = cy.nodes('.imei').length;
            var totalNumeros = cy.nodes('.numero').length;
            
            document.getElementById('stats').innerHTML = `
                📊 Estadísticas: <span class="badge badge-primary">Nodos: ${{totalNodos}}</span>
                <span class="badge badge-success">IMEI: ${{totalIMEI}}</span>
                <span class="badge badge-success">Números: ${{totalNumeros}}</span>
                <span class="badge badge-warning">Relaciones: ${{totalEdges}}</span>
            `;
        }} catch(e) {{
            console.error('Error al calcular estadísticas:', e);
            document.getElementById('stats').innerHTML = '📊 Estadísticas no disponibles';
        }}
    }}, 500);

    // ============ AUTOMOVE ============
    var automoveEnabled = true;
    var automoveRule = cy.automove({{
        nodesMatching: cy.nodes(), 
        reposition: 'drag', 
        dragWith: cy.edges() 
    }});

    document.getElementById('toggleAutomove').addEventListener('click', function() {{
        automoveEnabled = !automoveEnabled;
        automoveRule.enabled(automoveEnabled);
        this.textContent = automoveEnabled ? 'Desactivar movimiento en grupo' : 'Activar movimiento en grupo';
    }});

    document.getElementById('reLayout').addEventListener('click', function() {{ 
        cy.layout({{ name: 'cose', animate: true }}).run(); 
    }});
    
    document.getElementById('clearAllInfoBoxes').addEventListener('click', function() {{
        var container = document.getElementById('infoBoxContainer');
        container.innerHTML = '';
    }});

    // ============ INFOBOXES ============
    var infoBoxCounter = 0;
    var infoBoxContainer = document.getElementById('infoBoxContainer');
    
    function makeInfoBoxDraggable(element, handle) {{
        var isDragging = false;
        var offsetX, offsetY;
        
        handle.onmousedown = function(e) {{
            e.preventDefault();
            isDragging = true;
            offsetX = e.clientX - element.getBoundingClientRect().left;
            offsetY = e.clientY - element.getBoundingClientRect().top;
            element.style.cursor = 'grabbing';
            document.addEventListener('mousemove', elementDrag);
            document.addEventListener('mouseup', closeDrag);
        }};
        
        function elementDrag(e) {{
            if (!isDragging) return;
            e.preventDefault();
            element.style.left = (e.clientX - offsetX) + 'px';
            element.style.top = (e.clientY - offsetY) + 'px';
        }}
        
        function closeDrag() {{
            isDragging = false;
            element.style.cursor = 'default';
            document.removeEventListener('mousemove', elementDrag);
            document.removeEventListener('mouseup', closeDrag);
        }}
    }}

    // ============ DOBLE CLIC EN ARISTA ============
    cy.on('dbltap', 'edge', function(evt) {{
        var edge = evt.target;
        var source = edge.source();
        var target = edge.target();
        var contador = edge.data('contador') || 0;
        var tooltip = edge.data('tooltip') || '';
        
        var box = document.createElement('div');
        infoBoxCounter++;
        box.id = 'infoBox_' + infoBoxCounter;
        box.className = 'infoBox-class';
        
        var htmlContent = '<span class="close" onclick="document.getElementById(\\'' + box.id + '\\').remove()">✕</span>';
        htmlContent += '<h3 class="infoBoxHeader">🔗 Relación</h3>';
        htmlContent += '<div class="content">';
        htmlContent += '<div class="stats">';
        htmlContent += '<strong>' + (source.data('label') || 'IMEI') + '</strong><br>';
        htmlContent += '↕️ ' + contador + ' vinculaciones ↕️<br>';
        htmlContent += '<strong>' + (target.data('label') || 'Número') + '</strong>';
        htmlContent += '</div>';
        
        if (tooltip) {{
            var lineas = tooltip.split('\\n');
            htmlContent += '<p><strong>📅 Período:</strong> ' + (lineas[1] || 'No disponible') + '</p>';
            htmlContent += '<p><strong>📌 Fechas:</strong></p><ul>';
            
            for (var i = 2; i < lineas.length; i++) {{
                if (lineas[i].trim() && !lineas[i].startsWith('...')) {{
                    htmlContent += '<li>' + lineas[i] + '</li>';
                }}
            }}
            htmlContent += '</ul>';
        }}
        
        htmlContent += '</div>';
        box.innerHTML = htmlContent;
        
        infoBoxContainer.appendChild(box);
        
        var topOffset = 50 + (infoBoxCounter * 20) % 150;
        var leftOffset = 50 + (infoBoxCounter * 30) % 200;
        
        box.style.top = topOffset + 'px';
        box.style.left = leftOffset + 'px';
        
        var header = box.querySelector('.infoBoxHeader');
        if (header) makeInfoBoxDraggable(box, header);
    }});

    // ============ DOBLE CLIC EN NODO ============
    cy.on('dbltap', 'node', function(evt) {{
        var node = evt.target;
        var label = node.data('label') || 'Nodo';
        var totalRegistros = node.data('total_registros') || 0;
        
        var box = document.createElement('div');
        infoBoxCounter++;
        box.id = 'infoBox_' + infoBoxCounter;
        box.className = 'infoBox-class';
        
        var htmlContent = '<span class="close" onclick="document.getElementById(\\'' + box.id + '\\').remove()">✕</span>';
        htmlContent += '<h3 class="infoBoxHeader">📌 ' + label + '</h3>';
        htmlContent += '<div class="content">';
        
        if (node.hasClass('numero')) {{
            htmlContent += '<div class="stats">';
            htmlContent += '<p><strong>📱 Número de servicio</strong></p>';
            htmlContent += '<p><strong>📊 Total vinculaciones:</strong> ' + totalRegistros + '</p>';
            htmlContent += '</div>';
            
            // Recolectar TODAS las fechas de TODAS las aristas conectadas
            var todasFechas = [];
            var connectedEdges = node.connectedEdges();
            connectedEdges.forEach(function(edge) {{
                var fechasArista = edge.data('fechas');
                if (fechasArista && Array.isArray(fechasArista)) {{
                    todasFechas = todasFechas.concat(fechasArista);
                }}
            }});
            
            // Ordenar cronológicamente (formato dd/mm/yyyy HH:MM:SS)
            todasFechas.sort(function(a, b) {{
                var da = a.split(/[/ :]/);
                var db = b.split(/[/ :]/);
                return new Date(da[2], da[1]-1, da[0], da[3], da[4], da[5]) - 
                       new Date(db[2], db[1]-1, db[0], db[3], db[4], db[5]);
            }});
            
            if (todasFechas.length > 0) {{
                htmlContent += '<p><strong>📅 Todas las fechas (' + todasFechas.length + '):</strong></p>';
                htmlContent += '<ul style="max-height: 300px; overflow-y: auto; padding-left: 20px;">';
                todasFechas.forEach(function(fecha) {{
                    htmlContent += '<li>' + fecha + '</li>';
                }});
                htmlContent += '</ul>';
            }} else {{
                htmlContent += '<p>No hay fechas registradas</p>';
            }}
            
        }} else if (node.hasClass('imei')) {{
            var imeiCompleto = node.data('imei_completo') || '';
            htmlContent += '<div class="stats">';
            htmlContent += '<p><strong>📱 IMEI:</strong> ' + imeiCompleto + '</p>';
            htmlContent += '<p><strong>📊 Total vinculaciones:</strong> ' + totalRegistros + '</p>';
            htmlContent += '</div>';
            
            // También mostrar fechas para IMEI (opcional)
            var todasFechas = [];
            var connectedEdges = node.connectedEdges();
            connectedEdges.forEach(function(edge) {{
                var fechasArista = edge.data('fechas');
                if (fechasArista && Array.isArray(fechasArista)) {{
                    todasFechas = todasFechas.concat(fechasArista);
                }}
            }});
            todasFechas.sort(function(a, b) {{
                var da = a.split(/[/ :]/);
                var db = b.split(/[/ :]/);
                return new Date(da[2], da[1]-1, da[0], da[3], da[4], da[5]) - 
                       new Date(db[2], db[1]-1, db[0], db[3], db[4], db[5]);
            }});
            
            if (todasFechas.length > 0) {{
                htmlContent += '<p><strong>📅 Fechas de vinculación:</strong></p>';
                htmlContent += '<ul style="max-height: 300px; overflow-y: auto;">';
                todasFechas.forEach(function(fecha) {{
                    htmlContent += '<li>' + fecha + '</li>';
                }});
                htmlContent += '</ul>';
            }}
        }}
        
        htmlContent += '</div>';
        box.innerHTML = htmlContent;
        
        infoBoxContainer.appendChild(box);
        
        // Posicionamiento cascada
        var topOffset = 50 + (infoBoxCounter * 20) % 150;
        var leftOffset = 50 + (infoBoxCounter * 30) % 200;
        
        box.style.top = topOffset + 'px';
        box.style.left = leftOffset + 'px';
        
        var header = box.querySelector('.infoBoxHeader');
        if (header) makeInfoBoxDraggable(box, header);
    }});

    // ============ BÚSQUEDA ============
    var searchBox = document.getElementById('searchBox');
    searchBox.addEventListener('keyup', function() {{
        var query = this.value.toUpperCase().trim();
        cy.elements().removeClass('highlight');
        cy.elements().removeClass('edge-highlight');

        if (query.length > 0) {{
            var matchingNodes = cy.nodes().filter(function(node) {{
                var label = node.data('label') || '';
                return label.toUpperCase().includes(query);
            }});

            if (matchingNodes.length > 0) {{
                matchingNodes.addClass('highlight');
                
                matchingNodes.forEach(function(node) {{
                    node.connectedEdges().addClass('edge-highlight');
                }});
                
                cy.animate({{ 
                    fit: {{ 
                        eles: matchingNodes, 
                        padding: 100 
                    }}, 
                    duration: 400 
                }});
            }}
        }} else {{
            cy.animate({{ fit: true, duration: 400 }}); 
        }}
    }});

    // ============ MENÚ CONTEXTUAL ============
    var contextMenu = document.getElementById('contextMenu');
    var currentNode = null;

    cy.on('cxttap', 'node', function(evt) {{
        evt.preventDefault();
        currentNode = evt.target;
        var cyOffset = document.getElementById('cy').getBoundingClientRect();
        var x = evt.renderedPosition.x + cyOffset.left;
        var y = evt.renderedPosition.y + cyOffset.top;
        
        contextMenu.style.left = x + 'px';
        contextMenu.style.top = y + 'px';
        contextMenu.style.display = 'block';
    }});

    cy.on('tap', function(evt) {{
        if (evt.target === cy || evt.target.isEdge()) {{
            contextMenu.style.display = 'none';
        }}
    }});

    document.getElementById('assignIcon').addEventListener('click', function() {{
        contextMenu.style.display = 'none';
        if (currentNode) {{
            var iconUrl = prompt(
                "URL de la imagen para " + currentNode.data('label') + ":",
                "{ICON_EDIT_URL}"
            );
            if (iconUrl) {{
                currentNode.style({{
                    'background-image': iconUrl,
                    'background-fit': 'cover',
                    'shape': 'ellipse'
                }});
            }}
            currentNode = null;
        }}
    }});
    
    // ============ TECLA ESC ============
    document.addEventListener('keydown', function(e) {{
        if (e.key === 'Escape') {{
            document.getElementById('infoBoxContainer').innerHTML = '';
        }}
    }});
    
    console.log('✅ Cytoscape inicializado correctamente');
}});
</script>
</body>
</html>
"""
    return html