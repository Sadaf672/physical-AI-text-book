# Quickstart: Physical AI & Humanoid Robotics Course

## Prerequisites

### System Requirements
- **Operating System**: Ubuntu 22.04 LTS (recommended) or Windows 10/11 with WSL2
- **RAM**: 16GB minimum, 32GB recommended
- **Storage**: 100GB free space minimum
- **GPU**: NVIDIA RTX 3060 or higher (for AI inference and simulation)
- **CUDA**: Version 11.8 or higher

### Software Dependencies
- **Docker**: Version 20.10 or higher with nvidia-container-toolkit
- **ROS 2**: Humble Hawksbill distribution
- **Python**: Version 3.11
- **Node.js**: Version 18 or higher
- **Git**: Version 2.25 or higher

## Installation Steps

### 1. Clone the Repository
```bash
git clone https://github.com/your-org/ai-robotics-course.git
cd ai-robotics-course
```

### 2. Install System Dependencies

#### For Ubuntu 22.04:
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install ROS 2 Humble
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update
sudo apt install ros-humble-desktop
sudo apt install python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool build-essential

# Initialize rosdep
sudo rosdep init
rosdep update

# Install Docker and NVIDIA Container Toolkit
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### 3. Set Up Python Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip

# Install Python dependencies
pip install -r backend/requirements.txt
```

### 4. Set Up Frontend
```bash
cd frontend
npm install
cd ..
```

### 5. Set Up Docker Containers
```bash
# Build all services
docker-compose -f docker/docker-compose.yml build

# Start services (detached mode)
docker-compose -f docker/docker-compose.yml up -d
```

### 6. Initialize Database
```bash
# Set up PostgreSQL database
cd backend
python manage.py migrate
python manage.py createsuperuser
```

## Running the Course Modules

### Module 1: ROS 2 Nervous System
```bash
# Terminal 1: Start ROS 2 master
source /opt/ros/humble/setup.bash
ros2 daemon start

# Terminal 2: Launch the course environment
cd backend
source venv/bin/activate
python -m src.ros_module.launcher
```

### Module 2: Digital Twin
```bash
# Launch Gazebo simulation
cd simulation/gazebo
source /opt/ros/humble/setup.bash
ros2 launch course_simulation course_world.launch.py

# Or launch Unity Digital Twin (requires Unity license)
# Follow instructions in simulation/unity/README.md
```

### Module 3: NVIDIA Isaac Brain
```bash
# Start Isaac Sim (requires NVIDIA Omniverse account)
# Download and install Isaac Sim from NVIDIA Developer portal
# Launch with course-specific configurations:
./isaac-sim/python.sh -m course_ai.isaac.launcher --config=course_config.json
```

### Module 4: Vision-Language-Action Capstone
```bash
# Start the complete AI pipeline
cd backend
source venv/bin/activate
python -m src.ai.vla_capstone.launcher
```

## Web Interface Access

### Local Development
```bash
# Start the frontend development server
cd frontend
npm start
# Access at http://localhost:3000

# Start the backend API server
cd backend
source venv/bin/activate
python -m src.api.server
# API available at http://localhost:8000
```

### Production Build
```bash
# Build frontend for production
cd frontend
npm run build

# Serve with backend
cd backend
source venv/bin/activate
python -m src.api.server --production
```

## Hardware Setup (Optional)

### Unitree Go1 Robot
```bash
# Connect to robot via WiFi
# Update network configuration in hardware/unitree/config/network.yaml
# Test connection:
cd hardware/unitree
python test_connection.py --robot-ip YOUR_ROBOT_IP
```

### Hiwonder R1 Robot
```bash
# Connect via USB or network
# Install Hiwonder SDK:
cd hardware/hiwonder
bash install_sdk.sh
# Test basic movements:
python test_basic_movement.py
```

## Cloud Deployment (Ether Lab)

### AWS Setup
```bash
# Configure AWS credentials
aws configure

# Deploy to AWS (requires Terraform)
cd infrastructure/aws
terraform init
terraform plan -var="region=us-west-2"
terraform apply
```

## Common Commands

### Development
```bash
# Run tests
cd backend
python -m pytest tests/unit/
python -m pytest tests/simulation/

# Check code formatting
python -m black .
python -m isort .

# Run linting
python -m flake8 src/
```

### Simulation
```bash
# Run simulation with specific robot model
cd simulation/gazebo
ros2 launch course_simulation spawn_robot.launch.py robot_model:=unitree_go1

# Run AI model inference
cd backend
python -m src.ai.inference --model-path ai_models/vla/latest.pt --input-type=video
```

### Course Management
```bash
# Import course content
cd backend
python -m src.course.importer --file=course_content.json

# Generate progress reports
python -m src.analytics.progress_report --course-id=course-uuid
```

## Troubleshooting

### Docker Issues
- Ensure NVIDIA drivers are properly installed: `nvidia-smi`
- Restart Docker service: `sudo systemctl restart docker`
- Check container logs: `docker logs <container_name>`

### ROS 2 Issues
- Source ROS environment: `source /opt/ros/humble/setup.bash`
- Check ROS 2 daemon: `ros2 daemon status`
- Verify network configuration for multi-machine setups

### GPU Issues
- Verify CUDA installation: `nvidia-smi` and `nvcc --version`
- Check GPU memory: `nvidia-smi dmon -s u`
- Ensure proper Docker GPU access: `docker run --gpus all nvidia/cuda:11.8-devel nvidia-smi`

## Next Steps

1. Complete the course setup verification
2. Access the course content at http://localhost:3000
3. Begin with Module 1: ROS 2 Nervous System
4. Follow the structured learning path through all 4 modules
5. Complete the Vision-Language-Action capstone project