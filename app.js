// Indian states and cities data with coordinates
const indianLocations = {
    'Maharashtra': {
        coords: [19.7515, 75.7139],
        cities: {
            'Mumbai': [19.0760, 72.8777],
            'Pune': [18.5204, 73.8567],
            'Nagpur': [21.1458, 79.0882],
            'Nashik': [19.9975, 73.7898]
        }
    },
    'Karnataka': {
        coords: [15.3173, 75.7139],
        cities: {
            'Bangalore': [12.9716, 77.5946],
            'Mysore': [12.2958, 76.6394],
            'Mangalore': [12.9141, 74.8560],
            'Hubli': [15.3647, 75.1240]
        }
    },
    'Tamil Nadu': {
        coords: [11.1271, 78.6569],
        cities: {
            'Chennai': [13.0827, 80.2707],
            'Coimbatore': [11.0168, 76.9558],
            'Madurai': [9.9252, 78.1198],
            'Salem': [11.6643, 78.1460]
        }
    },
    'Delhi': {
        coords: [28.7041, 77.1025],
        cities: {
            'New Delhi': [28.6139, 77.2090],
            'North Delhi': [28.7041, 77.1025],
            'South Delhi': [28.5355, 77.2500]
        }
    },
    'West Bengal': {
        coords: [22.9868, 87.8550],
        cities: {
            'Kolkata': [22.5726, 88.3639],
            'Howrah': [22.5958, 88.2636],
            'Durgapur': [23.5204, 87.3119]
        }
    },
    'Gujarat': {
        coords: [22.2587, 71.1924],
        cities: {
            'Ahmedabad': [23.0225, 72.5714],
            'Surat': [21.1702, 72.8311],
            'Vadodara': [22.3072, 73.1812]
        }
    },
    'Rajasthan': {
        coords: [27.0238, 74.2179],
        cities: {
            'Jaipur': [26.9124, 75.7873],
            'Jodhpur': [26.2389, 73.0243],
            'Udaipur': [24.5854, 73.7125]
        }
    },
    'Uttar Pradesh': {
        coords: [26.8467, 80.9462],
        cities: {
            'Lucknow': [26.8467, 80.9462],
            'Kanpur': [26.4499, 80.3319],
            'Agra': [27.1767, 78.0081]
        }
    }
};

// DOM Elements
const disasterTypeSelect = document.getElementById('disasterType');
const stateSelect = document.getElementById('state');
const citySelect = document.getElementById('city');
const takeOffBtn = document.getElementById('takeOffBtn');
const scanAreaBtn = document.getElementById('scanAreaBtn');
const camOnBtn = document.getElementById('camOnBtn');
const cameraFeed = document.getElementById('cameraFeed');
const cameraError = document.getElementById('cameraError');
const detectionCount = document.getElementById('detectionCount');
const detectionLabel = document.getElementById('detectionLabel');
const selectBtn = document.getElementById('selectBtn');
const clearMarkersBtn = document.getElementById('clearMarkersBtn');

// State variables
let map = null;
let selectedDisasterType = null;
let selectedState = null;
let selectedCity = null;
let stream = null;
let model = null;
let detectionInterval = null;
let detectedPeople = 0;
let detectedAnimals = 0;
let cameraActive = false;
let detectionActive = false;
let detectionMarkers = [];
let markerCluster = null;
let droneAreaCircle = null;
let scanningAreaPolygon = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    initializeMap();
    populateStateDropdown();
    loadDetectionModel();
    setupEventListeners();
});

// Initialize Leaflet map centered on India
function initializeMap() {
    map = L.map('map', {
        center: [20.5937, 78.9629],
        zoom: 5,
        zoomControl: true
    });

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);
}

// Populate state dropdown
function populateStateDropdown() {
    Object.keys(indianLocations).forEach(state => {
        const option = document.createElement('option');
        option.value = state;
        option.textContent = state;
        stateSelect.appendChild(option);
    });
}

// Setup event listeners
function setupEventListeners() {
    disasterTypeSelect.addEventListener('change', handleDisasterTypeChange);
    stateSelect.addEventListener('change', handleStateChange);
    citySelect.addEventListener('change', handleCityChange);
    takeOffBtn.addEventListener('click', handleTakeOff);
    scanAreaBtn.addEventListener('click', handleScanArea);
    camOnBtn.addEventListener('click', handleCameraToggle);
    selectBtn.addEventListener('click', handleSelectLocation);
    clearMarkersBtn.addEventListener('click', () => {
        clearDetectionMarkers();
        detectionCount.textContent = '0';
        detectionLabel.textContent = 'N';
        detectedPeople = 0;
        detectedAnimals = 0;
    });
    document.getElementById('themeToggle').addEventListener('change', (e) => {
        console.log('Theme toggled:', e.target.checked);
    });
    document.getElementById('disasterNewsHeader').addEventListener('click', (e) => {
        e.currentTarget.classList.toggle('collapsed');
    });
}

// Handle disaster type selection
function handleDisasterTypeChange(e) {
    selectedDisasterType = e.target.value;
    stateSelect.disabled = false;
    
    // Show disaster info badge
    const disasterInfoDiv = document.getElementById('disasterInfo');
    const disasterIcon = document.getElementById('disasterIcon');
    const disasterText = document.getElementById('disasterText');
    
    const disasterData = {
        flood: { icon: '🌊', text: 'Flood Response', color: '#3b82f6' },
        earthquake: { icon: '🏚️', text: 'Earthquake Response', color: '#ef4444' },
        landslide: { icon: '⛰️', text: 'Landslide Response', color: '#8b5cf6' },
        cyclone: { icon: '🌀', text: 'Cyclone Response', color: '#06b6d4' }
    };
    
    const data = disasterData[selectedDisasterType];
    disasterIcon.textContent = data.icon;
    disasterText.textContent = data.text;
    disasterInfoDiv.style.display = 'block';
    disasterInfoDiv.querySelector('.disaster-badge').style.borderLeftColor = data.color;
    
    console.log(`${data.icon} ${data.text} Mode Activated`);
}

// Handle state selection
function handleStateChange(e) {
    selectedState = e.target.value;
    citySelect.innerHTML = '<option value="" disabled selected>Select City</option>';
    citySelect.disabled = false;

    const cities = indianLocations[selectedState].cities;
    Object.keys(cities).forEach(city => {
        const option = document.createElement('option');
        option.value = city;
        option.textContent = city;
        citySelect.appendChild(option);
    });

    const coords = indianLocations[selectedState].coords;
    map.setView(coords, 7);
    takeOffBtn.disabled = true;
}

// Handle city selection
function handleCityChange(e) {
    selectedCity = e.target.value;
    const coords = indianLocations[selectedState].cities[selectedCity];
    
    map.setView(coords, 12);
    L.marker(coords).addTo(map)
        .bindPopup(`<b>${selectedCity}</b><br>${selectedState}`)
        .openPopup();

    takeOffBtn.disabled = false;
}

// Handle select button
function handleSelectLocation() {
    if (selectedState && selectedCity) {
        alert(`Location confirmed: ${selectedCity}, ${selectedState}`);
    }
}

// Handle take off
function handleTakeOff() {
    if (!selectedState || !selectedCity) {
        alert('Please select a state and city first');
        return;
    }

    takeOffBtn.disabled = true;
    scanAreaBtn.disabled = false;
    alert(`Drone taking off from ${selectedCity}, ${selectedState}`);
}

// Handle scan area
function handleScanArea() {
    scanAreaBtn.disabled = true;
    camOnBtn.disabled = false;
    
    // Show drone scanning area on map
    showDroneScanningArea();
    
    alert('Scanning area activated. Camera feed is now available.');
}

// Show drone scanning area on map
function showDroneScanningArea() {
    if (!selectedCity || !selectedState) return;
    
    const coords = indianLocations[selectedState].cities[selectedCity];
    
    // Remove existing area if any
    if (droneAreaCircle) {
        map.removeLayer(droneAreaCircle);
    }
    if (scanningAreaPolygon) {
        map.removeLayer(scanningAreaPolygon);
    }
    
    // Create drone coverage area (circle)
    droneAreaCircle = L.circle(coords, {
        color: '#ff6b35',
        fillColor: '#ff6b35',
        fillOpacity: 0.15,
        radius: 2000, // 2km radius
        weight: 2,
        dashArray: '5, 10'
    }).addTo(map);
    
    // Create scanning grid pattern
    const gridSize = 0.01; // Grid cell size
    const gridPoints = [];
    
    for (let i = -2; i <= 2; i++) {
        for (let j = -2; j <= 2; j++) {
            gridPoints.push([
                coords[0] + (i * gridSize),
                coords[1] + (j * gridSize)
            ]);
        }
    }
    
    // Draw scanning pattern
    scanningAreaPolygon = L.polygon(gridPoints, {
        color: '#ffa500',
        fillColor: 'transparent',
        weight: 1,
        opacity: 0.3,
        dashArray: '3, 6'
    }).addTo(map);
    
    // Add disaster zone label
    const disasterLabel = {
        flood: '🌊 FLOOD ZONE',
        earthquake: '🏚️ EARTHQUAKE ZONE',
        landslide: '⛰️ LANDSLIDE ZONE',
        cyclone: '🌀 CYCLONE ZONE'
    };
    
    L.popup()
        .setLatLng(coords)
        .setContent(`
            <div style="text-align: center; padding: 8px;">
                <strong style="color: #ff6b35; font-size: 16px;">${disasterLabel[selectedDisasterType] || 'DISASTER ZONE'}</strong><br>
                <span style="color: #666;">Drone Coverage: 2km radius</span><br>
                <small style="color: #999;">Scanning for survivors...</small>
            </div>
        `)
        .openOn(map);
}

// Handle camera toggle
async function handleCameraToggle() {
    if (!cameraActive) {
        await startCamera();
    } else {
        stopCamera();
    }
}

// Start camera
async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment', width: 640, height: 480 }
        });
        
        cameraFeed.srcObject = stream;
        cameraFeed.style.display = 'block';
        cameraError.style.display = 'none';
        cameraActive = true;
        
        camOnBtn.textContent = 'Cam Off';
        camOnBtn.classList.remove('btn-secondary');
        camOnBtn.classList.add('btn-primary');
        
        clearMarkersBtn.disabled = false;
        
        startDetection();
    } catch (error) {
        console.error('Camera error:', error);
        cameraError.style.display = 'flex';
        cameraFeed.style.display = 'none';
    }
}

// Stop camera
function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    
    cameraFeed.srcObject = null;
    cameraFeed.style.display = 'none';
    cameraError.style.display = 'flex';
    cameraActive = false;
    
    camOnBtn.textContent = 'Cam On';
    camOnBtn.classList.remove('btn-primary');
    camOnBtn.classList.add('btn-secondary');
    
    stopDetection();
    clearDetectionMarkers();
}

// Load detection model
async function loadDetectionModel() {
    try {
        model = await cocoSsd.load();
        console.log('Detection model loaded');
    } catch (error) {
        console.error('Error loading model:', error);
    }
}

// Start detection
function startDetection() {
    if (!model || !cameraActive) return;
    
    detectionActive = true;
    detectionInterval = setInterval(detectObjects, 1000);
}

// Stop detection
function stopDetection() {
    if (detectionInterval) {
        clearInterval(detectionInterval);
        detectionInterval = null;
    }
    detectionActive = false;
}

// Detect objects (only people and animals)
async function detectObjects() {
    if (!model || !cameraFeed || !cameraActive) return;
    
    try {
        const predictions = await model.detect(cameraFeed);
        
        const relevantClasses = ['person', 'dog', 'cat', 'bird', 'horse', 'sheep', 'cow', 
                                 'elephant', 'bear', 'zebra', 'giraffe'];
        
        const relevantPredictions = predictions.filter(p => 
            relevantClasses.includes(p.class) && p.score > 0.6
        );
        
        // Count current frame detections
        let peopleCount = 0;
        let animalCount = 0;
        
        relevantPredictions.forEach(pred => {
            if (pred.class === 'person') {
                peopleCount++;
            } else {
                animalCount++;
            }
        });
        
        // Update counts with current frame data (not cumulative)
        const currentTotal = peopleCount + animalCount;
        
        // Update display with current detections
        detectionCount.textContent = currentTotal;
        detectionLabel.textContent = currentTotal > 0 ? currentTotal : 'N';
        
        // Show real-time detection info
        if (currentTotal > 0) {
            console.log(`Current frame: ${peopleCount} people, ${animalCount} animals`);
            
            // Add detection markers to map only for new detections
            addDetectionToMap(relevantPredictions);
        } else {
            console.log('No detections in current frame');
        }
        
    } catch (error) {
        console.error('Detection error:', error);
    }
}

// Add detection markers to map
function addDetectionToMap(predictions) {
    if (!selectedCity || !selectedState) return;
    
    // Get base coordinates of selected city
    const baseCoords = indianLocations[selectedState].cities[selectedCity];
    
    predictions.forEach((pred, index) => {
        // Create slight offset for each detection (simulating nearby locations)
        const latOffset = (Math.random() - 0.5) * 0.01;
        const lngOffset = (Math.random() - 0.5) * 0.01;
        const detectionCoords = [baseCoords[0] + latOffset, baseCoords[1] + lngOffset];
        
        // Choose icon color based on detection type
        const iconColor = pred.class === 'person' ? '#ff6b35' : '#ffa500';
        const iconHtml = pred.class === 'person' 
            ? `<div style="background-color: ${iconColor}; width: 24px; height: 24px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; font-size: 14px;">👤</div>`
            : `<div style="background-color: ${iconColor}; width: 24px; height: 24px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; font-size: 14px;">🐾</div>`;
        
        const customIcon = L.divIcon({
            html: iconHtml,
            className: 'custom-detection-marker',
            iconSize: [24, 24],
            iconAnchor: [12, 12]
        });
        
        // Create marker
        const marker = L.marker(detectionCoords, { icon: customIcon })
            .addTo(map)
            .bindPopup(`
                <div style="text-align: center; padding: 8px;">
                    <strong style="color: #ff6b35; font-size: 16px;">${pred.class.toUpperCase()}</strong><br>
                    <span style="color: #666;">Confidence: ${Math.round(pred.score * 100)}%</span><br>
                    <small style="color: #999;">Detected at ${new Date().toLocaleTimeString()}</small>
                </div>
            `);
        
        // Store marker reference
        detectionMarkers.push(marker);
        
        // Auto-open popup for first detection
        if (detectionMarkers.length === 1) {
            marker.openPopup();
        }
    });
    
    // Limit markers to prevent clutter (keep last 20)
    if (detectionMarkers.length > 20) {
        const oldMarker = detectionMarkers.shift();
        map.removeLayer(oldMarker);
    }
}

// Clear all detection markers from map
function clearDetectionMarkers() {
    detectionMarkers.forEach(marker => {
        map.removeLayer(marker);
    });
    detectionMarkers = [];
}
