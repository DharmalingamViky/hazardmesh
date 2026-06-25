# HazardMesh - System Diagrams

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Vehicles in India"
        V1[Vehicle 1<br/>Sensors Active]
        V2[Vehicle 2<br/>Sensors Active]
        V3[Vehicle N<br/>Sensors Active]
    end
    
    subgraph "Confluent Cloud Platform"
        T1[Sensor Data Topic]
        SP[Stream Processing]
        T2[Detection Events Topic]
    end
    
    subgraph "ML Processing"
        ML[ML Model<br/>Pothole Detection]
        DB[(Model Database)]
    end
    
    subgraph "Agent System"
        AG[Notification Agent]
        Q[Message Queue]
    end
    
    subgraph "Authorities"
        AUTH[Municipal Dashboard]
        ALERT[Alert System]
    end
    
    V1 -->|GPS, Vibration,<br/>Accelerometer| T1
    V2 -->|Sensor Data| T1
    V3 -->|Real-time Stream| T1
    
    T1 --> SP
    SP --> ML
    ML --> DB
    ML -->|Pothole Detected| T2
    
    T2 --> AG
    AG --> Q
    Q --> AUTH
    Q --> ALERT
    
    style V1 fill:#003478
    style V2 fill:#003478
    style V3 fill:#003478
    style T1 fill:#00B0FF
    style SP fill:#00B0FF
    style T2 fill:#00B0FF
    style ML fill:#4CAF50
    style AG fill:#FF9800
    style AUTH fill:#F44336
```

## Data Flow Sequence

```mermaid
sequenceDiagram
    participant V as Vehicle
    participant C as Confluent Cloud
    participant M as ML Model
    participant A as Agent
    participant Auth as Authorities
    
    V->>C: Emit sensor data (500ms interval)
    Note over V,C: GPS: 12.9716, 77.5946<br/>Vibration: 75<br/>Speed: 35 km/h
    
    C->>M: Stream data for analysis
    Note over C,M: Real-time processing<br/>Sub-second latency
    
    M->>M: Analyze patterns
    Note over M: Vibration threshold check<br/>Speed correlation<br/>Accelerometer analysis
    
    alt Pothole Detected
        M->>C: Publish detection event
        Note over M,C: Confidence: 87%<br/>Severity: High<br/>Location: 12.9716, 77.5946
        
        C->>A: Trigger notification
        A->>Auth: Send alert
        Note over A,Auth: Timestamp: 2026-06-23T08:30:00<br/>Priority: High<br/>Action Required
        
        Auth-->>A: Acknowledgment
        A-->>C: Status update
    else No Pothole
        M->>C: Continue monitoring
    end
```

## Component Architecture

```mermaid
graph LR
    subgraph "Frontend UI"
        MAP[Map Component]
        FLOW[Flow Diagram]
        STATS[Statistics]
        CTRL[Controls]
    end
    
    subgraph "State Management"
        HOOK[useSimulation Hook]
        STATE[Global State]
    end
    
    subgraph "Services Layer"
        VS[Vehicle Simulator]
        SD[Sensor Data Generator]
        ML[ML Model Simulator]
        AN[Agent Notifier]
    end
    
    subgraph "Data Layer"
        VD[Vehicle Data]
        PD[Pothole Data]
        ST[Statistics Data]
    end
    
    MAP --> HOOK
    FLOW --> HOOK
    STATS --> HOOK
    CTRL --> HOOK
    
    HOOK --> STATE
    STATE --> VS
    STATE --> SD
    STATE --> ML
    STATE --> AN
    
    VS --> VD
    SD --> VD
    ML --> PD
    AN --> PD
    
    VD --> ST
    PD --> ST
    
    style MAP fill:#61DAFB
    style FLOW fill:#61DAFB
    style STATS fill:#61DAFB
    style CTRL fill:#61DAFB
    style HOOK fill:#3178C6
    style VS fill:#4CAF50
    style SD fill:#4CAF50
    style ML fill:#4CAF50
    style AN fill:#4CAF50
```

## Simulation State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Running: Start Simulation
    Running --> Paused: Pause
    Paused --> Running: Resume
    Running --> Idle: Stop
    Paused --> Idle: Stop
    
    state Running {
        [*] --> VehicleUpdate
        VehicleUpdate --> SensorEmission
        SensorEmission --> MLAnalysis
        MLAnalysis --> PotholeDetection
        PotholeDetection --> Notification
        Notification --> StatisticsUpdate
        StatisticsUpdate --> VehicleUpdate
    }
    
    state PotholeDetection {
        [*] --> Analyzing
        Analyzing --> Detected: Threshold Exceeded
        Analyzing --> NotDetected: Below Threshold
        Detected --> [*]
        NotDetected --> [*]
    }
```

## ML Detection Algorithm Flow

```mermaid
flowchart TD
    START([Receive Sensor Data]) --> CHECK1{Vibration > 70?}
    
    CHECK1 -->|Yes| CHECK2{Speed < 40 km/h?}
    CHECK1 -->|No| NODETECT[No Detection]
    
    CHECK2 -->|Yes| CHECK3{Accel Y < -2?}
    CHECK2 -->|No| MEDIUM[Medium Confidence]
    
    CHECK3 -->|Yes| HIGH[High Confidence<br/>85-100%]
    CHECK3 -->|No| MEDIUM
    
    HIGH --> SEVERITY1{Confidence > 90?}
    SEVERITY1 -->|Yes| SEVERE[Severity: High]
    SEVERITY1 -->|No| MODERATE[Severity: Medium]
    
    MEDIUM --> SEVERITY2{Confidence > 75?}
    SEVERITY2 -->|Yes| MODERATE
    SEVERITY2 -->|No| LOW[Severity: Low]
    
    SEVERE --> CREATE[Create Pothole Event]
    MODERATE --> CREATE
    LOW --> CREATE
    NODETECT --> END([Continue Monitoring])
    
    CREATE --> NOTIFY[Trigger Notification]
    NOTIFY --> UPDATE[Update Statistics]
    UPDATE --> END
    
    style START fill:#4CAF50
    style HIGH fill:#F44336
    style SEVERE fill:#F44336
    style CREATE fill:#FF9800
    style NOTIFY fill:#FF9800
    style END fill:#4CAF50
```

## UI Layout Structure

```mermaid
graph TD
    ROOT[App Root] --> HEADER[Header Component]
    ROOT --> GRID[Grid Layout 2x2]
    
    GRID --> TL[Top Left:<br/>Map View]
    GRID --> TR[Top Right:<br/>Flow Diagram]
    GRID --> BL[Bottom Left:<br/>Statistics]
    GRID --> BR[Bottom Right:<br/>Controls]
    
    TL --> MAP[Leaflet Map]
    TL --> VM[Vehicle Markers]
    TL --> PM[Pothole Markers]
    
    TR --> FN[Flow Nodes]
    TR --> DS[Data Streams]
    TR --> AN[Animations]
    
    BL --> MC[Metric Cards]
    BL --> CH[Charts]
    BL --> AL[Activity Log]
    
    BR --> BTN[Control Buttons]
    BR --> SLD[Speed Slider]
    BR --> VC[Vehicle Controls]
    
    style ROOT fill:#1a1a1a
    style HEADER fill:#003478
    style TL fill:#2d2d2d
    style TR fill:#2d2d2d
    style BL fill:#2d2d2d
    style BR fill:#2d2d2d
```

## Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Stage"
        I1[Vehicle Position]
        I2[Sensor Readings]
        I3[Timestamp]
    end
    
    subgraph "Processing Stage"
        P1[Data Validation]
        P2[Threshold Check]
        P3[Pattern Analysis]
        P4[Confidence Scoring]
    end
    
    subgraph "Detection Stage"
        D1[Pothole Identified]
        D2[Location Recorded]
        D3[Severity Classified]
    end
    
    subgraph "Output Stage"
        O1[Map Marker]
        O2[Notification]
        O3[Statistics Update]
    end
    
    I1 --> P1
    I2 --> P1
    I3 --> P1
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
    
    P4 --> D1
    D1 --> D2
    D2 --> D3
    
    D3 --> O1
    D3 --> O2
    D3 --> O3
    
    style I1 fill:#003478
    style I2 fill:#003478
    style I3 fill:#003478
    style P1 fill:#00B0FF
    style P2 fill:#00B0FF
    style P3 fill:#00B0FF
    style P4 fill:#00B0FF
    style D1 fill:#4CAF50
    style D2 fill:#4CAF50
    style D3 fill:#4CAF50
    style O1 fill:#FF9800
    style O2 fill:#FF9800
    style O3 fill:#FF9800
```

## Real-time Statistics Flow

```mermaid
graph TB
    subgraph "Data Sources"
        VS[Vehicle Simulator]
        SD[Sensor Data]
        PD[Pothole Detections]
        ND[Notifications]
    end
    
    subgraph "Aggregation"
        AGG[Statistics Aggregator]
    end
    
    subgraph "Metrics"
        M1[Active Vehicles]
        M2[Total Sensor Data]
        M3[Potholes Detected]
        M4[Notifications Sent]
        M5[Detection Accuracy]
        M6[Response Time]
    end
    
    subgraph "Visualization"
        V1[Metric Cards]
        V2[Line Charts]
        V3[Activity Log]
    end
    
    VS --> AGG
    SD --> AGG
    PD --> AGG
    ND --> AGG
    
    AGG --> M1
    AGG --> M2
    AGG --> M3
    AGG --> M4
    AGG --> M5
    AGG --> M6
    
    M1 --> V1
    M2 --> V1
    M3 --> V1
    M4 --> V1
    M5 --> V1
    M6 --> V1
    
    M1 --> V2
    M3 --> V2
    
    PD --> V3
    ND --> V3
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DEV[Local Development]
        GIT[Git Repository]
    end
    
    subgraph "CI/CD"
        BUILD[Build Process]
        TEST[Automated Tests]
        LINT[Code Quality]
    end
    
    subgraph "Hosting"
        CDN[CDN Edge Network]
        STATIC[Static Files]
        SSL[SSL Certificate]
    end
    
    subgraph "Monitoring"
        PERF[Performance]
        ERROR[Error Tracking]
        ANALYTICS[Usage Analytics]
    end
    
    DEV --> GIT
    GIT --> BUILD
    BUILD --> TEST
    TEST --> LINT
    LINT --> CDN
    
    CDN --> STATIC
    CDN --> SSL
    
    STATIC --> PERF
    STATIC --> ERROR
    STATIC --> ANALYTICS
    
    style DEV fill:#4CAF50
    style BUILD fill:#00B0FF
    style CDN fill:#FF9800
    style PERF fill:#F44336
```

## Bangalore Map Coverage

```
┌─────────────────────────────────────────┐
│         Bangalore City Coverage         │
├─────────────────────────────────────────┤
│                                         │
│    Hebbal Flyover (13.0358, 77.5970)   │
│            ★                            │
│                                         │
│    Indiranagar (12.9716, 77.6412)      │
│            ★                            │
│                                         │
│    Koramangala (12.9352, 77.6245)      │
│            ★                            │
│                                         │
│    Marathahalli (12.9591, 77.6974)     │
│            ★                            │
│                                         │
│    Whitefield (12.9698, 77.7499)       │
│            ★                            │
│                                         │
│    Silk Board (12.9165, 77.6229)       │
│            ★                            │
│                                         │
│    Electronic City (12.8456, 77.6603)  │
│            ★                            │
│                                         │
└─────────────────────────────────────────┘

Legend:
★ = Pothole Hotspot Location
─ = Major Road Network
```

## Performance Optimization Strategy

```mermaid
graph TD
    START[Application Start] --> LOAD[Load Critical Resources]
    LOAD --> LAZY[Lazy Load Components]
    LAZY --> MEMO[Memoize Expensive Calculations]
    MEMO --> THROTTLE[Throttle Updates]
    THROTTLE --> VIRTUAL[Virtual Rendering]
    VIRTUAL --> BATCH[Batch State Updates]
    BATCH --> OPTIMIZE[Optimize Re-renders]
    OPTIMIZE --> MONITOR[Monitor Performance]
    MONITOR --> END[Smooth 60 FPS]
    
    style START fill:#4CAF50
    style END fill:#4CAF50
    style LOAD fill:#00B0FF
    style LAZY fill:#00B0FF
    style MEMO fill:#00B0FF
    style THROTTLE fill:#00B0FF
    style VIRTUAL fill:#00B0FF
    style BATCH fill:#00B0FF
    style OPTIMIZE fill:#00B0FF
    style MONITOR fill:#FF9800
```

---

## Usage in Presentations

These diagrams can be used in:
1. **Technical Presentations** - Show system architecture
2. **Demo Walkthroughs** - Explain data flow
3. **Documentation** - Reference architecture
4. **Team Onboarding** - Understand system design
5. **Stakeholder Meetings** - High-level overview

## Exporting Diagrams

To export these Mermaid diagrams:
1. Copy the diagram code
2. Visit [Mermaid Live Editor](https://mermaid.live)
3. Paste and export as PNG/SVG
4. Use in presentations or documentation

---

**Note**: All diagrams are created using Mermaid syntax and can be rendered in GitHub, GitLab, and most modern documentation tools.