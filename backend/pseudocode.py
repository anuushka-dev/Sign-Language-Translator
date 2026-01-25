

IMG_SIZE        = 128
WINDOW_TIME     = 1.0        # seconds
MIN_FRAMES      = 5
DOMINANCE       = 0.6
LOCK_DURATION   = 1.2        # base lock time
EXTRA_DELAY     = 0.5        # for ambiguous signs
#==== New values ====#
IMG_SIZE        = 128
WINDOW_TIME     = 0.7        # seconds
MIN_FRAMES      = 5
DOMINANCE       = 0.7
LOCK_DURATION   = 1.0        # base lock time
EXTRA_DELAY     = 0.4


AMBIGUOUS_SIGNS = [
    "A","S","E","M","N","T",      # closed fist depth
    "U","F",                      # finger spacing
    "I","L","G",                  # orientation
    "J","Z",                      # motion
    "P"                           # downward orientation
]

MOTION_SIGNS = ["J","Z"]          # NEVER resolved statically

CONFUSION_GROUPS = {

    # Closed fist + thumb ambiguity
    "A": ["A","S","E","M","N","T"],
    "S": ["A","S","E","M","N","T"],
    "E": ["A","S","E","M","N","T"],
    "M": ["A","S","E","M","N","T"],
    "N": ["A","S","E","M","N","T"],
    "T": ["A","S","E","M","N","T"],

    # Finger-count / palm-facing ambiguity
    "B": ["B","V","W","F","U"],
    "V": ["B","V","W","F","U"],
    "W": ["B","V","W","F","U"],
    "F": ["B","V","W","F","U"],
    "U": ["B","V","W","F","U"],

    # Hook / bent finger
    "X": ["X","D"],
    "D": ["X","D"],

    # Finger crossing
    "K": ["K","R"],
    "R": ["K","R"],

    # Orientation sensitive
    "I": ["I","L","G"],
    "L": ["I","L","G"],
    "G": ["I","L","G"],

    # Downward orientation
    "P": ["P","D"],
}

# ----------------------------
# STATE VARIABLES
# ----------------------------

pred_buffer      = deque()     # recent predictions
time_buffer      = deque()     # timestamps
locked_pred      = None
lock_time        = 0.0
last_committed   = None

# ----------------------------
# TTS STATE (SAFE)
# ----------------------------

tts_engine   = init_tts_engine(rate=150)   # init ONCE
tts_queue    = deque()
tts_busy     = False

# ----------------------------
# MAIN BACKEND LOOP
# ----------------------------

while system_running:

    frame, now = get_frame(), current_time()

    # 1️ HAND DETECTION
    landmarks = detect_hand(frame)
    if landmarks is None:
        continue

    # 2️ PREPROCESS INPUTS
    rgb_tensor  = preprocess_rgb(frame)
    skel_tensor = build_skeleton(landmarks)

    # 3️ MODEL INFERENCE
    probs = model_forward(rgb_tensor, skel_tensor)
    top3  = top_k(probs, k=3)
    primary = top3[0]

    # 4️ CONFUSION-AWARE CORRECTION (STATIC ONLY)
    if primary in CONFUSION_GROUPS and primary not in MOTION_SIGNS:
        allowed = CONFUSION_GROUPS[primary]
        primary = highest_prob_label(allowed, probs)

    # 5️ TEMPORAL BUFFER UPDATE
    pred_buffer.append(primary)
    time_buffer.append(now)

    # Sliding time window
    while time_buffer and (now - time_buffer[0]) > WINDOW_TIME:
        pred_buffer.popleft()
        time_buffer.popleft()

    # 6️ CONSENSUS CHECK
    final_pred = None
    if len(pred_buffer) >= MIN_FRAMES:
        label, count = most_common(pred_buffer)
        if (count / len(pred_buffer)) >= DOMINANCE:
            if locked_pred is None:
                locked_pred = label
                lock_time = now

    # 7️ LOCK HANDLING
    if locked_pred is not None:
        final_pred = locked_pred

        extra = EXTRA_DELAY if locked_pred in AMBIGUOUS_SIGNS else 0.0
        if (now - lock_time) > (LOCK_DURATION + extra):
            locked_pred = None

    # 8️ DUPLICATE SUPPRESSION
    if final_pred is not None:
        if final_pred != last_committed:
            commit_symbol(final_pred)
            last_committed = final_pred

            #  Queue TTS (NON-BLOCKING)
            tts_queue.append(final_pred)

    # 9️ EMIT CURRENT STATE
    emit_prediction(final_pred)

    # 10️ TTS WORKER (SAFE, ASYNC)
    if tts_queue and not tts_busy:
        tts_busy = True
        text = tts_queue.popleft()
        start_background_thread(
            target=speak_text,
            args=(tts_engine, text, on_tts_complete)
        )


def speak_text(engine, text, callback):
    engine.stop()
    engine.say(text)
    engine.runAndWait()
    callback()

def on_tts_complete():
    global tts_busy
    tts_busy = False
