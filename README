<a id="readme-top"></a>



<!-- PROJECT LOGO -->
<br />
<div align="center">
  <h3 align="center">Gesture Recognition</h3>
  <p align="center">Real-time webcam hand gesture recognition in Python with MediaPipe and OpenCV</p>
</div>



<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li>
      <a href="#usage">Usage</a>
      <ul>
        <li><a href="#how-it-works">How It Works</a></li>
        <li><a href="#limitations">Limitations</a></li>
      </ul>
    </li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
  </ol>
</details>



<!-- ABOUT THE PROJECT -->
## About The Project

A desktop app that reads your webcam, tracks up to two hands with MediaPipe's hand landmark model and names the gesture each hand is making, live on the video feed. It works from the 21 landmarks MediaPipe returns per hand, so no training data or custom model is needed: each gesture is defined by which fingers are extended, plus a few extra checks for gestures that depend on direction, spread or fingertip contact.

Built as a personal learning project to explore computer vision and real-time signal processing.

Features:
* Tracks up to two hands at once, labelled left and right
* Recognises 13 single-hand gestures and two two-handed combos
* Shows whether you are showing your palm or the back of your hand, and which way the hand points (up, down, left, right or tilted)
* Landmarks are smoothed with a One Euro filter, so labels don't flicker while the hand moves
* Classification is relative to the size of the hand, so it works close to and far from the camera
* Hand skeleton overlay and an FPS counter

### Built With

* Python 3.14
* [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) (Hand Landmarker task)
* OpenCV
* NumPy
* uv

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- GETTING STARTED -->
## Getting Started

To get a local copy up and running follow these simple example steps.

### Prerequisites
* [uv](https://docs.astral.sh/uv/getting-started/installation/) (it downloads a matching Python version automatically)
* A webcam

### Installation

1. Clone the repo
   ```sh
   git clone https://github.com/DV155/gesture-recognition.git
   cd gesture-recognition
   ```
2. Install the dependencies
   ```sh
   uv sync
   ```
3. Start the app
   ```sh
   uv run gesture-recognition
   ```

The MediaPipe model (`hand_landmarker.task`) is bundled with the package in `src/gesture_recognition/`, so there is nothing else to download. On first start your operating system may ask for permission to use the camera.

To install it as a command available anywhere on your system:
```sh
uv tool install git+https://github.com/DV155/gesture-recognition
gesture-recognition
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- USAGE -->
## Usage

Hold one or both hands in front of the camera. Each hand gets a label in the form `SIDE FACING DIRECTION: GESTURE`, for example `RIGHT PALM UP: PALM`. Press `Esc` or close the window to quit.

| Gesture | How to make it |
| --- | --- |
| `PALM` | All five fingers extended |
| `FIST` | All fingers curled |
| `THUMBS UP` / `THUMBS DOWN` | Only the thumb extended, pointing up or down |
| `TWO` | Index and middle finger extended, close together |
| `VICTORY` | Index and middle finger extended and spread apart |
| `FINGER GUNS` | Thumb and index finger extended |
| `THWIP` | Thumb, index and pinky extended |
| `DIO HORNS` | Index and pinky extended |
| `ON CALL` | Thumb and pinky extended |
| `THE BIRD` | Only the middle finger extended |
| `OK` | Thumb and index fingertips touching, other three fingers extended |

When both hands show the same gesture, a `BOTH:` label appears at the top of the window. Two combos have their own names:

| Both hands | Label |
| --- | --- |
| `PALM` + `PALM` | `ABSOLUTE CINEMA` |
| `FINGER GUNS` + `FINGER GUNS` | `TRIGONOMETRY` |

### How It Works

1. Each frame is mirrored and passed to MediaPipe's Hand Landmarker in video mode, which returns 21 landmarks per hand.
2. The 3D world landmarks go through a One Euro filter per hand, which smooths out jitter when the hand is still but keeps up when it moves fast.
3. A finger counts as extended when its tip is clearly further from the wrist than its middle joint; the thumb has its own check against the pinky knuckle and index base.
4. The resulting pattern of extended fingers is looked up in a table of gestures. Contact gestures like `OK` are checked first by measuring the distance between two fingertips relative to hand size.
5. Palm facing and pointing direction are worked out from the knuckle positions and the wrist-to-middle-knuckle vector.

### Limitations

* Uses the default camera (index 0) at 640×480; there is no option yet to choose another one
* Gestures are recognised from single frames, so moving gestures like waving are not supported
* Finger patterns that aren't in the table show as `UNKNOWN`
* Poor lighting or a hand at a steep angle to the camera can make finger detection unreliable

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

If you have a suggestion that would make this better, please fork the repo and create a pull request. You can also simply open an issue with the tag "enhancement".
Don't forget to give the project a star! Thanks again!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Top contributors:

<a href="https://github.com/DV155/gesture-recognition/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=DV155/gesture-recognition" alt="contrib.rocks image" />
</a>



<!-- LICENSE -->
## License

Distributed under the MIT license. See `LICENSE` for more information.

The bundled `hand_landmarker.task` model is provided by Google as part of [MediaPipe](https://github.com/google-ai-edge/mediapipe) under the Apache 2.0 license.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTACT -->
## Contact

Daniil Vasilcovschii - [LinkedIn](https://www.linkedin.com/in/daniil-vasilcovschii-903543358) - [GitHub](https://github.com/DV155)

Project Link: [https://github.com/DV155/gesture-recognition](https://github.com/DV155/gesture-recognition)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
