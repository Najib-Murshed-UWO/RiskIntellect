# RiskIntellect Frontend Dashboard

A modern, interactive dashboard for the RiskIntellect risk analytics platform.

## Features

- **Data Upload**: Upload files (CSV, JSON, TXT, XLSX) or enter text directly
- **Risk Matrix Visualization**: Interactive heatmap showing risk position
- **Forecast Plot**: Time series forecast with confidence intervals
- **Knowledge Graph Visualization**: Interactive network graph using Cytoscape.js
- **PDF Report Download**: Download comprehensive PDF reports

## Setup

1. **Serve the frontend**:
   ```bash
   # Using Python
   cd frontend
   python -m http.server 8080
   
   # Or using Node.js
   npx http-server frontend -p 8080
   ```

2. **Start the backend API**:
   ```bash
   # From project root
   uvicorn main:app --reload
   ```

3. **Open in browser**:
   ```
   http://localhost:8080
   ```

## Configuration

Update the API base URL in `app.js`:

```javascript
const API_BASE_URL = 'http://localhost:8000/api/v1';
```

Change this to match your backend API URL.

## Usage

1. **Upload Data**:
   - Drag and drop a file, or
   - Click "Select File" to browse, or
   - Enter text directly in the text area

2. **Configure Options**:
   - Check/uncheck: Include Graph, Include Forecast, Generate PDF

3. **Analyze**:
   - Click "Analyze Risk" button
   - Wait for workflow to complete

4. **View Results**:
   - Risk Matrix: See risk position on impact/likelihood matrix
   - Forecast: View 30/60/90 day forecasts
   - Knowledge Graph: Interactive graph of relationships
   - Download PDF: Get comprehensive report

## Technologies

- **Plotly.js**: Risk matrix and forecast charts
- **Cytoscape.js**: Knowledge graph visualization
- **Vanilla JavaScript**: No framework dependencies
- **Modern CSS**: Responsive design with gradients

## Browser Compatibility

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## File Structure

```
frontend/
├── index.html      # Main HTML structure
├── styles.css      # Styling
├── app.js          # Application logic
└── README.md       # This file
```

## API Integration

The dashboard integrates with these endpoints:

- `POST /api/v1/workflow/execute` - Execute workflow
- `GET /api/v1/workflow/{id}/pdf` - Download PDF

## Customization

### Colors

Edit `styles.css` to change the color scheme:

```css
/* Primary color */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Chart Settings

Modify chart configurations in `app.js`:

- Risk Matrix: `createRiskMatrixData()`
- Forecast: `updateForecastChart()`
- Graph: `updateKnowledgeGraph()`

## Troubleshooting

### CORS Issues

If you encounter CORS errors, ensure the backend has CORS enabled:

```python
# In app/api/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    ...
)
```

### API Connection

Check that:
1. Backend is running on `http://localhost:8000`
2. API base URL in `app.js` matches backend URL
3. Network tab shows API calls

### Graph Not Displaying

Ensure:
1. Cytoscape.js is loaded (check browser console)
2. Graph data is present in workflow response
3. Container element exists: `#knowledgeGraph`

## Future Enhancements

- Real-time updates via WebSockets
- Multiple workflow comparison
- Export data as CSV/JSON
- Custom chart configurations
- Dark mode theme
- Mobile responsive improvements
