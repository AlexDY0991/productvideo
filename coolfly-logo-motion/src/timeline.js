// ONE timeline for picture and sound (audio/synth.py parses the JSON below). Seconds; 30 fps; 120 BPM = 0.5 s/beat, 2 s/bar.
window.TL = {
  "fps": 30, "bpm": 120,
  "identDur": 10.0, "endDur": 4.0,
  "ident": {
    "ignite": 0.25, "pulses": [0.5, 1.0],
    "rotorDraw": [0.45, 1.25], "spinUp": [1.05, 1.95], "launch": 2.0,
    "flightKeys": [2.0, 2.38, 2.78, 3.10, 3.42, 3.95, 4.42],
    "bar1": [4.30, 4.55], "chip": [4.56, 4.78],
    "dotEnter": [4.92, 5.38], "dive": [5.48, 6.0], "apex": 6.0,
    "zip": [6.10, 6.16], "hopLand": 7.0,
    "fStem": [7.02, 7.20], "fMid": [7.12, 7.30], "fTop": [7.18, 7.36],
    "letters": 7.14, "letterStagger": 0.028, "letterDur": 0.72,
    "sweep": [8.0, 8.65], "spec": [8.12, 9.2, 9.7]
  },
  "ending": {
    "wipe": [0.0, 0.62], "bandStagger": 0.017, "bandLag": 0.04,
    "bars": [0.42, 0.95], "v": [0.80, 1.0], "letters": 0.50, "lock": 1.0,
    "sweep": [1.0, 1.5], "tagCN": [1.15, 1.75], "tagEN": [1.27, 1.87], "fade": [3.55, 4.0]
  }
};
