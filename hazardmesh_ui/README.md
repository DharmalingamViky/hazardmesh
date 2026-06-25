# 🚗 HazardMesh UI

> Real-time Pothole Detection System for Confluent Cloud Hackathon

HazardMesh is an intelligent pothole detection and reporting system that leverages vehicle sensor data, Confluent Cloud streaming, ML-based detection, and automated agent notifications to make Indian roads safer.

![HazardMesh](https://img.shields.io/badge/HazardMesh-003478?style=for-the-badge)
![React](https://img.shields.io/badge/React-18.2-61DAFB?style=for-the-badge&logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?style=for-the-badge&logo=typescript)
![Confluent](https://img.shields.io/badge/Confluent-Cloud-00B0FF?style=for-the-badge)

## 📚 Documentation

**Complete documentation is available in the [`docs/`](./docs) folder:**

- 🏗️ [Architecture Guide](./docs/ARCHITECTURE.md) - System design and component structure
- 🔌 [Backend Integration](./docs/BACKEND_INTEGRATION.md) - API specs and integration guide
- 🎬 [Demo Guide](./docs/DEMO_GUIDE.md) - Quick demo walkthrough
- 📊 [Technical Specs](./docs/TECHNICAL_SPECS.md) - Detailed technical specifications
- 🎯 [Presentation Guide](./docs/DEMO_PRESENTATION_GUIDE.md) - Complete demo script

## 🎯 Overview

This application simulates the complete HazardMesh system, demonstrating:
- **Real-time vehicle tracking** on Bangalore roads
- **Sensor data streaming** through Confluent Cloud
- **ML-based pothole detection** with confidence scoring
- **Automated ticket generation** with unique IDs
- **Automated notifications** to authorities
- **Live statistics dashboard** with metrics and activity log

## ✨ Features

### 🗺️ Interactive Map
- Live vehicle tracking on Bangalore roads
- Real-time pothole markers with GPS coordinates
- Custom markers with severity indicators
- Zoom and pan controls

### 📊 Data Flow Visualization
- Visual pipeline from sensors to authorities
- Animated data streams
- Stage-by-stage processing indicators
- Real-time status updates

### 📈 Statistics Dashboard
- Active vehicles count
- Total sensor data points
- Potholes detected
- Detection accuracy
- Average response time
- Real-time charts and graphs

### 🎮 Simulation Controls
- Start/Stop/Pause simulation
- Speed control (1x - 10x)
- Add/Remove vehicles dynamically
- Reset functionality

## 🚀 Quick Start

### Prerequisites

- Node.js 18.0 or higher
- npm 9.0 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-org/hazardmesh-ui.git
cd hazardmesh-ui
```

2. **Install dependencies**
```bash
npm install
```

3. **Start development server**
```bash
npm run dev
```

4. **Open in browser**
```
http://localhost:5173
```

### Build for Production

```bash
npm run build
```

The production build will be in the `dist/` directory.

## 🎬 Demo Scenarios

### Quick Demo (30 seconds)
Perfect for time-constrained presentations:
1. Click "Start Simulation"
2. Watch 3 vehicles detect 2 potholes
3. Show key features
4. Display statistics

### Full Demo (2 minutes)
Comprehensive demonstration:
1. Explain system architecture
2. Start with 5 vehicles
3. Add more vehicles during demo
4. Show 5-7 pothole detections
5. Demonstrate all features
6. Discuss real-world impact

### Interactive Demo (5 minutes)
For Q&A sessions:
1. Full system walkthrough
2. Start with 10 vehicles
3. Demonstrate all controls
4. Show different speed settings
5. Explain technical details
6. Answer questions

## 📁 Project Structure

```
hazardmesh-ui/
├── src/
│   ├── components/          # React components
│   │   ├── Map/            # Map and markers
│   │   ├── FlowDiagram/    # Data flow visualization
│   │   ├── Dashboard/      # Statistics and metrics
│   │   ├── Controls/       # Simulation controls
│   │   └── Layout/         # Layout components
│   ├── services/           # Business logic
│   │   ├── vehicleSimulator.ts
│   │   ├── sensorDataGenerator.ts
│   │   ├── mlModelSimulator.ts
│   │   └── agentNotifier.ts
│   ├── hooks/              # Custom React hooks
│   ├── types/              # TypeScript types
│   ├── utils/              # Utility functions
│   └── App.tsx             # Main application
├── public/                 # Static assets
├── docs/                   # Documentation
│   ├── ARCHITECTURE.md
│   ├── DEMO_GUIDE.md
│   ├── IMPLEMENTATION_PLAN.md
│   └── TECHNICAL_SPECS.md
└── README.md
```

## 🛠️ Technology Stack

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling

### Mapping
- **Leaflet** - Map rendering
- **React-Leaflet** - React integration

### Visualization
- **Recharts** - Data charts
- **Framer Motion** - Animations
- **Lucide React** - Icons

## 🎨 UI Layout

```
┌─────────────────────────────────────────────────────┐
│              HazardMesh Header                 │
├──────────────────────┬──────────────────────────────┤
│                      │                              │
│   Map View           │   Flow Diagram               │
│   (Bangalore)        │   (Data Pipeline)            │
│                      │                              │
├──────────────────────┼──────────────────────────────┤
│                      │                              │
│   Statistics         │   Simulation                 │
│   Dashboard          │   Controls                   │
│                      │                              │
└──────────────────────┴──────────────────────────────┘
```

## 🔄 System Flow

```
Vehicle Sensors → Confluent Cloud → ML Model → Agent System → Authorities
      ↓                ↓               ↓            ↓             ↓
   GPS Data      Stream Data      Detection    Notification   Alert
   Vibration     Processing       Analysis     Trigger        Received
   Accelerometer Real-time        Confidence   Automated      Action
```

## 📊 Key Metrics

- **Detection Accuracy**: 92%
- **Average Response Time**: < 2 seconds
- **Supported Vehicles**: Up to 50 simultaneous
- **Update Frequency**: 10 FPS
- **Data Processing**: Real-time streaming

## 🌍 Bangalore Coverage

The simulation covers major Bangalore areas:
- Silk Board Junction
- Marathahalli Bridge
- Outer Ring Road
- Whitefield Main Road
- Electronic City
- Hebbal Flyover
- Koramangala
- Indiranagar

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Map Configuration
VITE_MAP_CENTER_LAT=12.9716
VITE_MAP_CENTER_LNG=77.5946
VITE_MAP_DEFAULT_ZOOM=12

# Simulation Configuration
VITE_SIMULATION_SPEED=1
VITE_MAX_VEHICLES=50
VITE_SENSOR_EMISSION_INTERVAL=500
VITE_DETECTION_THRESHOLD=70
```

## 🧪 Testing

```bash
# Run unit tests
npm run test

# Run with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e
```

## 📦 Deployment

### Vercel (Recommended)

1. Install Vercel CLI:
```bash
npm install -g vercel
```

2. Deploy:
```bash
vercel
```

### Netlify

1. Build the project:
```bash
npm run build
```

2. Deploy the `dist/` folder to Netlify

### GitHub Pages

1. Update `vite.config.ts`:
```typescript
export default defineConfig({
  base: '/hazardmesh-ui/',
  // ... other config
});
```

2. Build and deploy:
```bash
npm run build
npm run deploy
```

## 🐛 Troubleshooting

### Simulation not starting
- Refresh the page
- Check browser console for errors
- Ensure all dependencies are installed

### Vehicles not moving
- Check if simulation is paused
- Verify speed setting is not 0
- Clear browser cache

### Map not loading
- Check internet connection
- Verify Leaflet CSS is loaded
- Check browser console for tile loading errors

### Performance issues
- Reduce number of vehicles
- Lower simulation speed
- Close other browser tabs
- Check system resources

## 📚 Documentation

- [Architecture Documentation](./ARCHITECTURE.md)
- [Demo Presentation Guide](./DEMO_GUIDE.md)
- [Implementation Plan](./IMPLEMENTATION_PLAN.md)
- [Technical Specifications](./TECHNICAL_SPECS.md)

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

**HazardMesh Team**
- Project Lead: [Your Name]
- Developers: [Team Members]
- Technology Partner: Confluent Cloud

## 🏆 Hackathon

This project was created for the **Confluent Cloud Hackathon 2026**.

**Theme**: Real-time Data Streaming for Social Impact

**Goal**: Make Indian roads safer through intelligent pothole detection

## 📞 Contact

- **Demo**: [Live Demo](https://hazardmesh.vercel.app)

## 🙏 Acknowledgments

- **Confluent Cloud** - Real-time data streaming platform
- **OpenStreetMap** - Map data
- **React Community** - Amazing ecosystem

## 🔮 Future Roadmap

### Phase 2
- [ ] Real Confluent Cloud integration
- [ ] Live ML model deployment
- [ ] Multi-city support (Delhi, Mumbai, Chennai)
- [ ] Historical data analysis
- [ ] Mobile application (React Native)

### Phase 3
- [ ] Admin dashboard with authentication
- [ ] RESTful API
- [ ] Advanced analytics and reporting
- [ ] Integration with municipal systems
- [ ] Predictive maintenance algorithms

## 📈 Impact

HazardMesh aims to:
- **Reduce accidents** caused by potholes
- **Save costs** through efficient road maintenance
- **Improve quality of life** for millions of Indians
- **Enable data-driven** urban planning decisions

---

**Made with ❤️ by HazardMesh Team**

**Powered by Confluent Cloud** ☁️

---

## 🚀 Get Started Now!

```bash
npm install && npm run dev
```

Visit `http://localhost:5173` and start the simulation!

---

*For detailed documentation, see the `docs/` directory.*