# Air Canvas 🖐️✍️

Air Canvas is an interactive machine learning application that turns your webcam and hand gestures into a virtual mouse and drawing tool. It is specifically designed to integrate seamlessly with **Microsoft Whiteboard**, allowing you to draw in the air without touching your mouse or keyboard!

Powered by Python, OpenCV, and the modern **Mediapipe Tasks API**, this application is fully compatible with Python 3.13.

## Features

- **Automated Setup:** Automatically downloads the required Mediapipe hand landmark models on first run.
- **Auto-Launch:** Instantly launches Microsoft Whiteboard when the script starts.
- **Gesture Controls:** Intuitive, 3-gesture system to handle all drawing, moving, and selecting actions.
- **Smooth Tracking:** Configured for high responsiveness and precise cursor mapping.

## Prerequisites

- Python 3.13 (or compatible version)
- A working webcam
- Microsoft Whiteboard installed on your Windows machine (default on Windows 10/11)

## Installation

1. Navigate to the project directory:

   ```bash
   cd C:\Users\Pranav\OneDrive\Documents\air_canvas
   ```

2. Install the required Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## How to Run

Execute the main script from your terminal:

```bash
python air_canvas.py
```

*Note: Give it a few seconds to boot up and launch Microsoft Whiteboard automatically.*

## Gesture Controls

The application uses intuitive hand gestures to control the mouse. The camera feed will display color-coded text letting you know exactly what mode is currently active.

| Gesture | Action | Description |
| :--- | :--- | :--- |
| **Index Finger Only** ☝️ | **Write / Draw** (Magenta) | Keep only your index finger raised. This simulates holding down the left mouse button. Move your finger to draw on the canvas. |
| **Index + Middle (Apart)** ✌️ | **Hover / Move** (Green) | Raise your index and middle fingers and keep them separated (like a peace sign). This moves your mouse cursor without clicking or drawing. |
| **Index + Middle (Joined)** 🤏 | **Select / Click** (Cyan) | While hovering, pinch your index and middle fingers together until they touch. This triggers a left mouse click to select options in the toolbar! |
| **Four Fingers** 🖐️ | **Wipe Board** | Open your hand (Index, Middle, Ring, Pinky raised) to instantly wipe and clear the entire Microsoft Whiteboard canvas. |

## Exiting the Application

To safely exit the application:

1. Click on the small camera preview window (`Air Canvas Camera View`) to make sure it is in focus.
2. Press the **ESC** key on your keyboard.

Enjoy your futuristic drawing experience!
