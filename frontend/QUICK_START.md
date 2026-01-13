# Quick Start Guide - RiskIntellect Dashboard

## 5-Minute Setup

### Step 1: Start Backend
```bash
# From project root
uvicorn main:app --reload
```
Backend runs on `http://localhost:8000`

### Step 2: Start Frontend
```bash
# Option 1: Python
cd frontend
python -m http.server 8080

# Option 2: Node.js
npx http-server frontend -p 8080

# Option 3: VS Code Live Server
# Right-click index.html → "Open with Live Server"
```

### Step 3: Open Dashboard
Open browser: `http://localhost:8080`

## Quick Test

1. **Enter sample text**:
   ```
   Critical security vulnerability detected in payment processing system. 
   Customer data at risk. Immediate action required.
   ```

2. **Click "Analyze Risk"**

3. **View results**:
   - Risk Matrix shows position
   - Forecast shows trend
   - Graph shows relationships
   - Download PDF report

## Sample Data

### Text Input Example
```
Data breach risk identified in customer database. 
High likelihood of unauthorized access. 
Financial impact could be significant. 
Recommend implementing enhanced security controls.
```

### File Upload
- CSV files with risk data
- JSON files with structured risk information
- Text files with risk descriptions

## Troubleshooting

**Dashboard not loading?**
- Check browser console (F12)
- Verify backend is running
- Check API URL in `app.js`

**No data showing?**
- Check network tab for API calls
- Verify CORS is enabled in backend
- Check backend logs for errors

**Graph not rendering?**
- Ensure Cytoscape.js loaded (check console)
- Verify graph data in workflow response
- Try refreshing the page

## Next Steps

- Customize colors in `styles.css`
- Modify chart settings in `app.js`
- Add more visualizations
- Integrate with authentication
