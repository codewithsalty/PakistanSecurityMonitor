# Pakistan Security Monitor - User Guide

## Introduction

The Pakistan Security Monitor is an interactive dashboard that provides real-time intelligence on security incidents across Pakistan. This guide will help you navigate the system and make the most of its features.

## Getting Started

### Accessing the Dashboard

1. Launch the application by running:
   ```
   streamlit run main.py
   ```
2. The dashboard will open in your default web browser at http://localhost:8501

### Dashboard Overview

The main dashboard is divided into several sections:

1. **Navigation Sidebar**: Access different views and features
2. **Map View**: Interactive map showing incident locations
3. **Statistics Panel**: Key metrics and trends
4. **Incident List**: Detailed list of security incidents
5. **Analysis Tools**: Advanced filtering and analysis options

## Key Features

### Interactive Map

The map displays security incidents across Pakistan:

- **Zoom**: Scroll to zoom in/out
- **Pan**: Click and drag to move the map
- **Incident Details**: Click on markers to view incident information
- **Heatmap Toggle**: Switch between marker and heatmap views
- **Region Filter**: Select specific regions to focus on

### Incident Filtering

Refine the displayed incidents using various filters:

- **Date Range**: Select specific time periods
- **Incident Type**: Filter by categories (terrorism, civil unrest, etc.)
- **Severity Level**: Filter by impact level
- **Location**: Filter by province or city
- **Keyword Search**: Search incident descriptions

### Trend Analysis

Analyze security trends over time:

- **Time Series Charts**: View incident frequency over time
- **Comparative Analysis**: Compare different regions or incident types
- **Seasonal Patterns**: Identify recurring patterns

### Reports

Generate and export reports:

1. Configure report parameters in the Reports section
2. Select data to include
3. Choose the report format (PDF, CSV, Excel)
4. Click "Generate Report"
5. Download the generated report

## Advanced Features

### Custom Alerts

Set up alerts for specific security conditions:

1. Navigate to the Alerts section
2. Define alert criteria (location, incident type, etc.)
3. Set notification method (email, dashboard)
4. Save alert configuration

### Data Export

Export data for external analysis:

1. Apply desired filters to the data
2. Click the Export button
3. Select export format
4. Save the exported file

### Saved Views

Create and save custom dashboard configurations:

1. Set up filters and views as desired
2. Click "Save View" in the sidebar
3. Name your saved view
4. Access saved views from the sidebar

## Troubleshooting

### Common Issues

1. **Map Not Loading**:
   - Check your internet connection
   - Try refreshing the browser
   - Clear browser cache

2. **Data Not Updating**:
   - Check the last update timestamp
   - Click the refresh button
   - Restart the application

3. **Export Errors**:
   - Ensure you have write permissions for the destination folder
   - Try a different export format
   - Reduce the amount of data being exported

### Getting Help

For additional assistance:

- Check the documentation in the docs folder
- Contact technical support at support@pakistansecuritymonitor.org
- Submit issues through the project's issue tracker

## Best Practices

1. **Regular Updates**: Refresh the dashboard periodically for the latest data
2. **Specific Filtering**: Use specific filters for more relevant results
3. **Data Verification**: Cross-reference critical information with multiple sources
4. **Save Important Views**: Save frequently used configurations as saved views
5. **Export Important Data**: Export critical data for offline access and backup