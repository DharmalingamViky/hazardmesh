export const BANGALORE_CENTER = {
  lat: 12.9716,
  lng: 77.5946
};

export const BANGALORE_BOUNDS = {
  north: 13.1500,
  south: 12.7500,
  east: 77.8500,
  west: 77.3500
};

export const SAMPLE_ROUTES = [
  // Outer Ring Road Circuit
  [
    { lat: 12.9165, lng: 77.6229 },
    { lat: 12.9352, lng: 77.6245 },
    { lat: 12.9591, lng: 77.6974 },
    { lat: 12.9698, lng: 77.7499 },
    { lat: 12.9591, lng: 77.6974 },
    { lat: 12.9352, lng: 77.6245 },
  ],
  // Inner Ring Road Circuit
  [
    { lat: 12.9716, lng: 77.5946 },
    { lat: 12.9716, lng: 77.6412 },
    { lat: 12.9352, lng: 77.6245 },
    { lat: 12.9165, lng: 77.6229 },
    { lat: 12.9716, lng: 77.5946 },
  ],
  // Whitefield Route
  [
    { lat: 12.9698, lng: 77.7499 },
    { lat: 12.9591, lng: 77.6974 },
    { lat: 12.9352, lng: 77.6245 },
    { lat: 12.9716, lng: 77.6412 },
  ],
  // Electronic City Route
  [
    { lat: 12.8456, lng: 77.6603 },
    { lat: 12.9165, lng: 77.6229 },
    { lat: 12.9352, lng: 77.6245 },
  ],
  // Hebbal Route
  [
    { lat: 13.0358, lng: 77.5970 },
    { lat: 12.9716, lng: 77.5946 },
    { lat: 12.9716, lng: 77.6412 },
  ],
];

export const POTHOLE_HOTSPOTS = [
  { name: "Silk Board Junction", lat: 12.9165, lng: 77.6229 },
  { name: "Marathahalli Bridge", lat: 12.9591, lng: 77.6974 },
  { name: "Outer Ring Road", lat: 12.9352, lng: 77.6245 },
  { name: "Whitefield Main Road", lat: 12.9698, lng: 77.7499 },
  { name: "Electronic City", lat: 12.8456, lng: 77.6603 },
  { name: "Hebbal Flyover", lat: 13.0358, lng: 77.5970 },
  { name: "Koramangala", lat: 12.9352, lng: 77.6245 },
  { name: "Indiranagar", lat: 12.9716, lng: 77.6412 },
];

export function getRandomRoute() {
  return SAMPLE_ROUTES[Math.floor(Math.random() * SAMPLE_ROUTES.length)];
}

export function isNearHotspot(lat: number, lng: number, threshold = 0.005): boolean {
  return POTHOLE_HOTSPOTS.some(hotspot => {
    const distance = Math.sqrt(
      Math.pow(hotspot.lat - lat, 2) + Math.pow(hotspot.lng - lng, 2)
    );
    return distance < threshold;
  });
}
