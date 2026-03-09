# ASTRA: A Self-Learning Telescope Mount

**ASTRA** is a low-cost, automated Alt-Azimuth telescope tracking system developed as a B.Tech(Honors) project at **RV University**. The system utilizes computer vision and embedded motor control to autonomously track celestial objects, specifically the Moon, in real-time.

---

## 🔭 Project Overview

Traditional astronomical tracking requires expensive equatorial mounts to counter Earth's rotation. ASTRA provides an affordable alternative by using a **closed-loop feedback system** that relies solely on visual input from a camera to maintain the target at the center of the field of view.

* 
**Closed-Loop Control:** Translates visual positional errors into real-time motor corrections.


* 
**Alt-Azimuth Design:** Employs two axes of motion—Azimuth (horizontal) and Altitude (vertical).


* 
**Modular Architecture:** Designed for easy replacement or expansion of mechanical and electronic components.



---

## 🛠️ Technical Specifications

### Hardware Requirements

* 
**Microcontroller:** ESP32 (acting as the central command processor).


* 
**Actuators:** 2× NEMA 17 Stepper Motors.


* 
**Drivers:** 2× DRV8825 stepper drivers (configured for precise current control and microstepping).


* 
**Power:** 12V DC Power Supply.


* 
**Mount:** Custom-built plywood frame with a lazy Susan bearing for azimuth and a pivoted cradle for altitude.


* 
**Feedback:** Mobile phone camera utilized for real-time video acquisition.



### Software Stack

* 
**Computer Vision:** OpenCV (Python) for contour extraction and centroid localization of the Moon.


* 
**Firmware:** Arduino IDE (C++) for converting serial commands into STEP/DIR pulse sequences.


* 
**Communication:** USB Serial (COM) interface operating at 115200 baud.



---

## ⚙️ Methodology & Implementation

1. 
**Image Capture:** A live feed from a mobile phone is transmitted to a PC application.


2. 
**Detection:** The software converts frames to grayscale and applies brightness thresholding to isolate the lunar disc.


3. 
**Coordinate Calculation:** The system identifies the centroid of the Moon and computes the pixel offset $(\Delta x, \Delta y)$ from the frame center.


4. 
**Motion Correction:** A proportional controller converts the pixel error into motor steps, which are sent via serial to the ESP32.


5. 
**Actuation:** The ESP32 generates high-frequency pulses to drive the NEMA 17 motors via the DRV8825 drivers to re-center the Moon.



---

## 📈 Performance & Results

* 
**Stability:** Successfully maintains the Moon's position with a centroid drift of less than 10 pixels for runs exceeding 30 minutes.


* 
**Accuracy:** Achieved smooth trajectory following through experimental calibration of steps-per-degree and camera Field of View (FOV).



---

## 👥 Contributors

* 
**Satyatma Chincholi** (1RVU23CSE414) 


* 
**Sai Venkata Jaswant Kolupuri** (1RVU23CSE397) 


* 
**Shiva Dhanush S** (1RVU23CSE428) 


* 
**Guide:** Prof. Veena S 



---

**Institution:** School of Computer Science and Engineering, RV University, Bengaluru.
