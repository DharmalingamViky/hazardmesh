import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import { Icon } from 'leaflet';
import { Vehicle } from '../../types/vehicle';
import { Pothole } from '../../types/pothole';
import { BANGALORE_CENTER } from '../../utils/bangaloreData';
import 'leaflet/dist/leaflet.css';
import { useEffect } from 'react';

// Fix for default marker icons in React-Leaflet
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

delete (Icon.Default.prototype as any)._getIconUrl;
Icon.Default.mergeOptions({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
});

interface MapViewProps {
  vehicles: Vehicle[];
  potholes: Pothole[];
}

function MapUpdater({ vehicles }: { vehicles: Vehicle[] }) {
  const map = useMap();
  
  useEffect(() => {
    if (vehicles.length > 0) {
      const bounds = vehicles.map(v => [v.position.lat, v.position.lng] as [number, number]);
      if (bounds.length > 0) {
        map.fitBounds(bounds, { padding: [50, 50], maxZoom: 13 });
      }
    }
  }, [vehicles.length, map]);
  
  return null;
}

export const MapView = ({ vehicles, potholes }: MapViewProps) => {
  const vehicleIcon = (color: string) => new Icon({
    iconUrl: `data:image/svg+xml;base64,${btoa(`
      <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="${color}" stroke="white" stroke-width="2"/>
        <path d="M12 8 L12 12 L15 15" stroke="white" stroke-width="2" fill="none"/>
      </svg>
    `)}`,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
    popupAnchor: [0, -16],
  });
  
  const potholeIcon = (severity: string) => {
    const color = severity === 'high' ? '#ef4444' : severity === 'medium' ? '#f59e0b' : '#10b981';
    return new Icon({
      iconUrl: `data:image/svg+xml;base64,${btoa(`
        <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24">
          <path d="M12 2 L2 22 L22 22 Z" fill="${color}" stroke="white" stroke-width="2"/>
          <text x="12" y="18" text-anchor="middle" fill="white" font-size="12" font-weight="bold">!</text>
        </svg>
      `)}`,
      iconSize: [32, 32],
      iconAnchor: [16, 32],
      popupAnchor: [0, -32],
    });
  };
  
  return (
    <MapContainer
      center={[BANGALORE_CENTER.lat, BANGALORE_CENTER.lng]}
      zoom={12}
      style={{ height: '100%', width: '100%' }}
      className="z-0"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      <MapUpdater vehicles={vehicles} />
      
      {vehicles.map(vehicle => (
        <Marker
          key={vehicle.id}
          position={[vehicle.position.lat, vehicle.position.lng]}
          icon={vehicleIcon(vehicle.color || '#003478')}
        >
          <Popup>
            <div className="text-sm">
              <p className="font-bold">{vehicle.id}</p>
              <p>Speed: {vehicle.speed.toFixed(1)} km/h</p>
              <p>Location: {vehicle.position.lat.toFixed(4)}, {vehicle.position.lng.toFixed(4)}</p>
            </div>
          </Popup>
        </Marker>
      ))}
      
      {potholes.map(pothole => (
        <Marker
          key={pothole.id}
          position={[pothole.location.lat, pothole.location.lng]}
          icon={potholeIcon(pothole.severity)}
        >
          <Popup>
            <div className="text-sm">
              <p className="font-bold text-red-600 text-lg mb-2">🚨 Pothole Detected!</p>
              <div className="space-y-1">
                <p><strong>Severity:</strong> <span className="capitalize">{pothole.severity}</span></p>
                <p><strong>Confidence:</strong> {pothole.confidence.toFixed(1)}%</p>
                <p><strong>Location:</strong> {pothole.location.lat.toFixed(4)}, {pothole.location.lng.toFixed(4)}</p>
                <p><strong>Detected:</strong> {new Date(pothole.detectedAt).toLocaleTimeString()}</p>
                {pothole.ticketId && (
                  <div className="mt-2 p-2 bg-green-100 rounded border border-green-300">
                    <p className="font-bold text-green-800">🎫 Ticket Created</p>
                    <p className="text-green-700"><strong>ID:</strong> {pothole.ticketId}</p>
                    <p className="text-green-700"><strong>Status:</strong> {pothole.ticketStatus?.toUpperCase()}</p>
                    <p className="text-xs text-green-600 mt-1">✅ Submitted to Authorities</p>
                  </div>
                )}
                {!pothole.ticketId && (
                  <p className="text-yellow-600">⏳ Creating ticket...</p>
                )}
              </div>
            </div>
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
};
