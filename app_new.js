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

// State variables
let map = null;
let selectedState = null;
let selectedCity = null;
let stream = null;
let model = null;
let detectionInterval = null;
let detectedPeople = 0;
let detectedAnimals = 0;
let cameraActive = false;
let detectionActive = false;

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
        center: [20.5937, 78.9629], // Center of India
        zoom: 5,
        zoomControl: true
    });

    // Use dark theme tiles
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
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
    stateSelect.addEventListener('change', handleStateChange);
    citySelect.addEventListener('change', handleCityChange);
    takeOffBtn.addEventListener('click', handleTakeOff);
    scanAreaBtn.addEventListener('click', handleScanArea);
    camOnBtn.addEventListener('click', handleCameraToggle);
    selectBtn.addEventListener('click', handleSelectLocation);
}

// Handle state selection
function handleStateChange(e) {
    selectedState = e.target.value;
    citySelect.innerHTML = '<option value="" disabled selected>Select City</option>';
    citySelect.disabled = false;

    // Populate cities
    const cities = indianLocations[selectedState].cities;
    Object.keys(cities).forEach(city => {
        const option = document.createElement('option');
        option.value = city;
        option.textContent = city;
        citySelect.appendChild(option);
    });

    // Zoom to state
    const coords = indianLocations[selectedState].coords;
    map.setView(coords, 7);

    takeOffBtn.disabled = true;
}

// Handle city selection
function handleCityChange(e) {
    selectedCity = e.target.value;
    const coords = indianLocations[selectedState].cities[selectedCity];
    
    // Zoom to city
    map.setView(coords, 12);
    
    // Add marker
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
    
    // Simulate drone takeoff
    alert(`Drone taking off from ${selectedCity}, ${selectedState}`);
}

// Handle scan area
function handleScanArea() {
    scanAreaBtn.disabled = true;
    camOnBtn.disabled = false;
    alert('Scanning area... Camera feed will be available');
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
        
        // Start detection automatically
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
        
        // Filter for people and animals only
        const relevantClasses = ['person', 'dog', 'cat', 'bird', 'horse', 'sheep', 'cow', 
                                 'elephant', 'bear', 'zebra', 'giraffe'];
        
        const relevantPredictions = predictions.filter(p => 
            relevantClasses.includes(p.class) && p.score > 0.6
        );
        
        // Count people and animals
        let peopleCount = 0;
        let animalCount = 0;
        
        relevantPredictions.forEach(pred => {
            if (pred.class === 'person') {
                peopleCount++;
            } else {
                animalCount++;
            }
        });
        
        // Update detection count
        const totalDetections = peopleCount + animalCount;
        if (totalDetections > 0) {
            detectedPeople = Math.max(detectedPeople, peopleCount);
            detectedAnimals = Math.max(detectedAnimals, animalCount);
            
            const total = detectedPeople + detectedAnimals;
            detectionCount.textContent = total;
            detectionLabel.textContent = total > 0 ? total : 'N';
            
            // Log to console
            console.log(`Detected: ${peopleCount} people, ${animalCount} animals`);
        }
        
    } catch (error) {
        console.error('Detection error:', error);
    }
}

// Theme toggle
document.getElementById('themeToggle').addEventListener('change', (e) => {
    // Theme toggle functionality (placeholder)
    console.log('Theme toggled:', e.target.checked);
});

// Disaster news toggle
document.getElementById('disasterNewsHeader').addEventListener('click', (e) => {
    e.currentTarget.classList.toggle('collapsed');
});
