// RiskIntellect Dashboard - Main Application Logic

// Configuration
const API_BASE_URL = 'http://localhost:8000/api/v1';
let currentWorkflowId = null;
let currentWorkflowData = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    setupFileUpload();
    setupDragAndDrop();
});

// Setup file input
function setupFileUpload() {
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');
    
    fileInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            showStatus('uploadStatus', `File selected: ${file.name}`, 'success');
        }
    });
}

// Setup drag and drop
function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.style.background = '#f0f2ff';
    });
    
    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.style.background = '#f8f9ff';
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.style.background = '#f8f9ff';
        
        const file = e.dataTransfer.files[0];
        if (file) {
            document.getElementById('fileInput').files = e.dataTransfer.files;
            showStatus('uploadStatus', `File dropped: ${file.name}`, 'success');
        }
    });
}

// Execute complete workflow
async function executeWorkflow() {
    const fileInput = document.getElementById('fileInput');
    const textInput = document.getElementById('textInput').value;
    const includeGraph = document.getElementById('includeGraph').checked;
    const includeForecast = document.getElementById('includeForecast').checked;
    const includePDF = document.getElementById('includePDF').checked;
    
    if (!fileInput.files[0] && !textInput.trim()) {
        showStatus('uploadStatus', 'Please upload a file or enter text', 'error');
        return;
    }
    
    showLoading(true);
    showStatus('uploadStatus', 'Processing workflow...', 'info');
    
    try {
        const formData = new FormData();
        
        if (fileInput.files[0]) {
            formData.append('file', fileInput.files[0]);
        }
        
        if (textInput.trim()) {
            formData.append('text', textInput);
        }
        
        const options = {
            include_graph: includeGraph,
            include_forecast: includeForecast,
            include_pdf: includePDF,
            forecast_periods: parseInt(document.getElementById('forecastPeriod').value)
        };
        
        formData.append('options', JSON.stringify(options));
        
        const response = await fetch(`${API_BASE_URL}/workflow/execute`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        
        if (result.status === 'completed') {
            currentWorkflowId = result.workflow_id;
            currentWorkflowData = result;
            
            // Update UI with results
            updateDashboard(result);
            showStatus('uploadStatus', 'Analysis completed successfully!', 'success');
            document.getElementById('downloadPdfBtn').disabled = false;
        } else {
            throw new Error(result.error || 'Workflow failed');
        }
        
    } catch (error) {
        console.error('Workflow error:', error);
        showStatus('uploadStatus', `Error: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

// Update dashboard with results
function updateDashboard(data) {
    if (!data.result) return;
    
    const result = data.result;
    
    // Update quick stats
    updateQuickStats(result);
    
    // Update risk matrix
    if (result.risk_score) {
        updateRiskMatrix(result.risk_score);
    }
    
    // Update forecast chart
    if (result.forecast) {
        updateForecastChart(result.forecast);
    }
    
    // Update knowledge graph
    if (result.graph) {
        updateKnowledgeGraph(result.graph);
    }
}

// Update quick stats
function updateQuickStats(result) {
    const statsCard = document.getElementById('quickStats');
    statsCard.style.display = 'block';
    
    if (result.risk_score) {
        document.getElementById('severityValue').textContent = 
            `${result.risk_score.severity_score.toFixed(1)}/100`;
        
        const severity = result.risk_score.severity_score;
        let level = 'Low';
        if (severity >= 85) level = 'Critical';
        else if (severity >= 70) level = 'High';
        else if (severity >= 50) level = 'Medium';
        
        document.getElementById('statusValue').textContent = level;
    }
    
    if (result.entities && result.entities.risk_category) {
        document.getElementById('categoryValue').textContent = result.entities.risk_category;
    }
}

// Update risk matrix
function updateRiskMatrix(riskScore) {
    const impact = riskScore.impact_rating || 'Medium';
    const likelihood = riskScore.likelihood_probability || 0.5;
    
    // Convert to matrix coordinates (1-5 scale)
    const impactLevel = getImpactLevel(impact);
    const likelihoodLevel = Math.min(5, Math.max(1, Math.ceil(likelihood * 5)));
    
    // Create risk matrix data
    const matrixData = createRiskMatrixData(impactLevel, likelihoodLevel, riskScore.severity_score);
    
    const layout = {
        title: 'Risk Matrix',
        xaxis: {
            title: 'Likelihood',
            tickmode: 'linear',
            tick0: 1,
            dtick: 1,
            range: [0.5, 5.5]
        },
        yaxis: {
            title: 'Impact',
            tickmode: 'linear',
            tick0: 1,
            dtick: 1,
            range: [0.5, 5.5]
        },
        width: 600,
        height: 500,
        showlegend: false
    };
    
    Plotly.newPlot('riskMatrix', matrixData, layout, {responsive: true});
}

// Create risk matrix data
function createRiskMatrixData(impact, likelihood, severity) {
    // Create heatmap data
    const z = [];
    const colors = [];
    
    for (let i = 5; i >= 1; i--) {
        const row = [];
        const colorRow = [];
        for (let j = 1; j <= 5; j++) {
            const riskLevel = i * j;
            row.push(riskLevel);
            
            // Color coding
            if (riskLevel >= 20) colorRow.push('#e74c3c'); // Critical - Red
            else if (riskLevel >= 12) colorRow.push('#f39c12'); // High - Orange
            else if (riskLevel >= 6) colorRow.push('#f1c40f'); // Medium - Yellow
            else colorRow.push('#2ecc71'); // Low - Green
        }
        z.push(row);
        colors.push(colorRow);
    }
    
    // Add scatter point for current risk
    const scatterData = {
        x: [likelihood],
        y: [impact],
        mode: 'markers',
        marker: {
            size: 20,
            color: '#8b5cf6',
            symbol: 'star',
            line: {
                color: 'white',
                width: 2
            }
        },
        name: `Risk (${severity.toFixed(1)})`,
        type: 'scatter'
    };
    
    const heatmapData = {
        z: z,
        type: 'heatmap',
        colorscale: [
            [0, '#2ecc71'], // Low - Green
            [0.3, '#f1c40f'], // Medium - Yellow
            [0.6, '#f39c12'], // High - Orange
            [1, '#e74c3c'] // Critical - Red
        ],
        showscale: true,
        colorbar: {
            title: 'Risk Level',
            titleside: 'right'
        }
    };
    
    return [heatmapData, scatterData];
}

// Get impact level from rating
function getImpactLevel(rating) {
    const levels = {
        'Critical': 5,
        'High': 4,
        'Medium': 3,
        'Low': 2,
        'Negligible': 1
    };
    return levels[rating] || 3;
}

// Update forecast chart
function updateForecastChart(forecastData) {
    if (!forecastData.forecast_dates || !forecastData.forecast_values) {
        return;
    }
    
    const dates = forecastData.forecast_dates.map(d => new Date(d));
    const values = forecastData.forecast_values;
    const lower = forecastData.lower_bound || values.map(v => v * 0.9);
    const upper = forecastData.upper_bound || values.map(v => v * 1.1);
    
    const trace1 = {
        x: dates,
        y: values,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Forecast',
        line: { color: '#667eea', width: 3 },
        marker: { size: 6 }
    };
    
    const trace2 = {
        x: dates,
        y: upper,
        type: 'scatter',
        mode: 'lines',
        name: 'Upper Bound',
        line: { color: 'transparent' },
        showlegend: false,
        hoverinfo: 'skip'
    };
    
    const trace3 = {
        x: dates,
        y: lower,
        type: 'scatter',
        mode: 'lines',
        name: 'Lower Bound',
        line: { color: 'transparent' },
        fill: 'tonexty',
        fillcolor: 'rgba(102, 126, 234, 0.2)',
        showlegend: false,
        hoverinfo: 'skip'
    };
    
    const layout = {
        title: 'Risk Severity Forecast',
        xaxis: {
            title: 'Date',
            type: 'date'
        },
        yaxis: {
            title: 'Severity Score',
            range: [0, 100]
        },
        hovermode: 'x unified',
        showlegend: true,
        height: 400
    };
    
    Plotly.newPlot('forecastChart', [trace1, trace2, trace3], layout, {responsive: true});
}

// Update knowledge graph
function updateKnowledgeGraph(graphData) {
    if (!graphData.nodes || !graphData.edges) {
        return;
    }
    
    // Prepare Cytoscape elements
    const elements = [];
    
    // Add nodes
    graphData.nodes.forEach(node => {
        elements.push({
            data: {
                id: node.id,
                label: node.label,
                type: node.type,
                ...node.properties
            }
        });
    });
    
    // Add edges
    graphData.edges.forEach(edge => {
        elements.push({
            data: {
                id: `${edge.source}-${edge.target}`,
                source: edge.source,
                target: edge.target,
                label: edge.relationship,
                severity: edge.severity,
                likelihood: edge.likelihood,
                weight: edge.weight
            }
        });
    });
    
    // Initialize Cytoscape
    const cy = cytoscape({
        container: document.getElementById('knowledgeGraph'),
        elements: elements,
        style: [
            {
                selector: 'node',
                style: {
                    'label': 'data(label)',
                    'width': 60,
                    'height': 60,
                    'background-color': function(ele) {
                        const type = ele.data('type');
                        const colors = {
                            'Risk': '#e74c3c',
                            'Asset': '#3498db',
                            'Threat': '#f39c12',
                            'Control': '#2ecc71',
                            'Vulnerability': '#9b59b6'
                        };
                        return colors[type] || '#95a5a6';
                    },
                    'color': '#fff',
                    'text-valign': 'center',
                    'text-halign': 'center',
                    'font-size': '12px',
                    'font-weight': 'bold',
                    'border-width': 2,
                    'border-color': '#fff'
                }
            },
            {
                selector: 'edge',
                style: {
                    'width': function(ele) {
                        return (ele.data('weight') || 0.5) * 5;
                    },
                    'line-color': function(ele) {
                        const severity = ele.data('severity') || 0;
                        if (severity >= 80) return '#e74c3c';
                        if (severity >= 60) return '#f39c12';
                        if (severity >= 40) return '#f1c40f';
                        return '#2ecc71';
                    },
                    'target-arrow-color': function(ele) {
                        const severity = ele.data('severity') || 0;
                        if (severity >= 80) return '#e74c3c';
                        if (severity >= 60) return '#f39c12';
                        if (severity >= 40) return '#f1c40f';
                        return '#2ecc71';
                    },
                    'target-arrow-shape': 'triangle',
                    'curve-style': 'bezier',
                    'label': 'data(label)',
                    'font-size': '10px',
                    'text-rotation': 'autorotate',
                    'text-margin-y': -10
                }
            }
        ],
        layout: {
            name: 'cose',
            animate: true,
            animationDuration: 1000
        }
    });
    
    // Store cytoscape instance for later use
    window.cyInstance = cy;
}

// Reset graph layout
function resetGraphLayout() {
    if (window.cyInstance) {
        window.cyInstance.layout({
            name: 'cose',
            animate: true,
            animationDuration: 1000
        }).run();
    }
}

// Export graph
function exportGraph() {
    if (window.cyInstance) {
        const png = window.cyInstance.png({ scale: 2, full: true });
        const link = document.createElement('a');
        link.download = 'knowledge_graph.png';
        link.href = png;
        link.click();
    }
}

// Download PDF
async function downloadPDF() {
    if (!currentWorkflowId) {
        showStatus('pdfStatus', 'No workflow available', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/workflow/${currentWorkflowId}/pdf`);
        
        if (!response.ok) {
            throw new Error('PDF not found');
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `risk_report_${currentWorkflowId}.pdf`;
        link.click();
        window.URL.revokeObjectURL(url);
        
        showStatus('pdfStatus', 'PDF downloaded successfully!', 'success');
    } catch (error) {
        console.error('PDF download error:', error);
        showStatus('pdfStatus', `Error: ${error.message}`, 'error');
    }
}

// Refresh matrix
function refreshMatrix() {
    if (currentWorkflowData && currentWorkflowData.result && currentWorkflowData.result.risk_score) {
        updateRiskMatrix(currentWorkflowData.result.risk_score);
    }
}

// Update forecast
function updateForecast() {
    if (currentWorkflowData && currentWorkflowData.result && currentWorkflowData.result.forecast) {
        updateForecastChart(currentWorkflowData.result.forecast);
    }
}

// Show loading overlay
function showLoading(show) {
    document.getElementById('loadingOverlay').style.display = show ? 'flex' : 'none';
}

// Show status message
function showStatus(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.className = `status-message ${type}`;
    
    if (type === 'success' || type === 'error') {
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}
