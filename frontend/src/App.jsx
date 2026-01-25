import "./index.css";
import { motion, AnimatePresence } from "framer-motion";
import { Mail, Github, Linkedin } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import WebcamPanel from "./components/WebcamPanel";
import OutputPanel from "./components/OutputPanel";
import "./components/fade.css";

export default function App() {
  const [ws, setWs] = useState(null);
  const [symbol, setSymbol] = useState("—");
  const [text, setText] = useState("");
  const [helpOpen, setHelpOpen] = useState(false);
  const [helpTab, setHelpTab] = useState("usage"); // "usage" | "complaint"

  useEffect(() => {
  if (helpOpen) {
    document.body.style.overflow = "hidden";
  } else {
    document.body.style.overflow = "auto";
  }
}, [helpOpen]);

useEffect(() => {
  const handleEsc = (e) => {
    if (e.key === "Escape") {
      setHelpOpen(false);
      setHelpTab("usage");
    }
  };

  if (helpOpen) {
    window.addEventListener("keydown", handleEsc);
  }

  return () => window.removeEventListener("keydown", handleEsc);
}, [helpOpen]);




  /* =========================
     WEBSOCKET CONNECT
  ========================= */
  useEffect(() => {
    const socket = new WebSocket("ws://localhost:8000/ws");

    socket.onmessage = e => {
      const msg = JSON.parse(e.data);
      if (msg.text !== undefined) setText(msg.text);
      if (msg.symbol !== undefined) setSymbol(msg.symbol);
    };

    setWs(socket);
    return () => socket.close();
  }, []);

  return (
    <div  className="w-full min-h-screen full-screen bg-gradient-to-br from-[#0f0f17] to-[#2c1f3d] text-white overflow-x-hidden scroll-smooth"
    >
            {/* NAVBAR */}
      <nav className="fixed top-0 h-20 w-full z-50 backdrop-blur-lg bg-bg-black/30 border-b border-white/10 py-4 px-8 flex justify-between items-center text-[#98A1BC]">
        <h1 className="text-2xl font-bold tracking-wide"></h1>
        <div className="flex gap-8 text-lg">
          <a href="#home" className="hover:text-[#50577A] transition">Home</a>
          <a href="#about" className="hover:text-[#50577A] transition">About</a>
          <a href="#featured" className="hover:text-[#50577A] transition">Featured</a>
          <button
            onClick={() => {
              setHelpOpen(true);
              setHelpTab("usage");
          }}
          className="hover:text-[#50577A] transition"
          >
           Help
        </button>
        </div>
      </nav>

      {/* ================= HERO SECTION ================= bg-gradient-to-br from-[#0f0f17] to-[#2c1f3d] */}
      <section id="home" className="min-h-screen flex flex-col justify-center items-center text-center px-6 text-[#98A1BC] pt-20 relative">
      <h1 className="text-7xl font-extrabold leading-tight">Sign Language Translator</h1>
      <div className="mt-10 text-3xl text-white/70">
        Real-time · Stable · Speech-enabled
      </div>



  {/* ================= MAIN CONTENT ================= bg-[#0f172a]*/}
        <main className="mt-[30px] pt-10 px-12">
        <div className="mx-auto max-w-8xl grid grid-cols-2 gap-10">
       {/* ---------- LEFT CARD : WEBCAM ---------- */}
          <div className="rounded-2xl bg-[#0f0f17] shadow-lg">
            {/* Webcam Placeholder */}
            <WebcamPanel ws={ws} />
          </div>

          {/* ---------- RIGHT CARD : OUTPUT ---------- */}
          <div className="rounded-2xl bg-[#0f0f17] p-6 shadow-lg">
            <h2 className="mb-4 text-xl font-semibold">
              Recognition Output
            </h2>

            {/* Predicted Letter */}
                <OutputPanel symbol={symbol} text={text} />
          </div>
        </div>
      </main>
       </section>

      {/* ================= ABOUT PROJECT ================= bg-gradient-to-br from-[#0f0f17] to-[#2c1f3d]*/}
<section
  id="about"
  className="w-full py-32 px-12 text-[#98A1BC]"
>
  <div className="mx-auto max-w-5xl text-center">
    <motion.h2
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6 }}
      className="text-6xl font-bold mb-10 text-white"
    >
      About the Project
    </motion.h2>

    <motion.p
      initial={{ opacity: 0 }}
      whileInView={{ opacity: 1 }}
      viewport={{ once: true }}
      transition={{ delay: 0.2 }}
      className="text-xl leading-relaxed mb-10"
    >
      This project is a real-time Sign Language Translator designed to bridge
      communication between sign language users and non-signers using computer
      vision and deep learning.
    </motion.p>

    <motion.p
      initial={{ opacity: 0 }}
      whileInView={{ opacity: 1 }}
      viewport={{ once: true }}
      transition={{ delay: 0.35 }}
      className="text-xl leading-relaxed mb-10"
    >
      Unlike basic gesture recognition systems, this application focuses on
      stability, temporal consistency, and real-world usability. The backend
      continuously analyzes hand movements, confirms intentional gestures over
      time, and converts them into accurate text output.
    </motion.p>

    <motion.p
      initial={{ opacity: 0 }}
      whileInView={{ opacity: 1 }}
      viewport={{ once: true }}
      transition={{ delay: 0.5 }}
      className="text-xl leading-relaxed"
    >
      The system is built with a multimodal deep learning model that combines
      visual hand features and skeletal information, ensuring robust performance
      even for visually similar signs. All recognition logic is handled on the
      backend, making the frontend lightweight, responsive, and reliable.
    </motion.p>
  </div>
</section>

    {/* ================= FUTURE WORK =================  bg-[#0C1A2B]*/}
<section id="featured"   className="w-full py-32 px-12 text-[#98A1BC]"
>
  <div className="mx-auto max-w-6xl text-center">
    <motion.h2
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6 }}
      className="text-6xl font-bold mb-12 text-white"
    >
      Future Work
    </motion.h2>

    <div className="grid grid-cols-1 md:grid-cols-2 gap-16 text-left">
      {/* Item 1 */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ delay: 0.1 }}
      >
        <h3 className="text-2xl font-semibold mb-4 text-white">
          Word & Sentence-Level Recognition
        </h3>
        <p className="text-lg leading-relaxed">
          Extend the current letter-based recognition system to support full
          words and continuous sentence formation using temporal sequence
          modeling techniques such as recurrent networks or transformers.
        </p>
      </motion.div>

      {/* Item 2 */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ delay: 0.2 }}
      >
        <h3 className="text-2xl font-semibold mb-4 text-white">
          Self-Supervised & Few-Shot Learning
        </h3>
        <p className="text-lg leading-relaxed">
          Reduce dependency on labeled datasets by incorporating self-supervised
          and few-shot learning methods, enabling faster adaptation to new sign
          variations and users.
        </p>
      </motion.div>

      {/* Item 3 */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ delay: 0.3 }}
      >
        <h3 className="text-2xl font-semibold mb-4 text-white">
          Multilingual Sign Language Support
        </h3>
        <p className="text-lg leading-relaxed">
          Expand the system beyond ASL by training and integrating models for
          other sign languages, making the platform accessible to a broader
          global audience.
        </p>
      </motion.div>

      {/* Item 4 */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ delay: 0.4 }}
      >
        <h3 className="text-2xl font-semibold mb-4 text-white">
          Mobile & Edge Deployment
        </h3>
        <p className="text-lg leading-relaxed">
          Optimize the model for mobile and edge devices using techniques such
          as model quantization and pruning to enable offline, low-latency
          sign language translation.
        </p>
      </motion.div>
    </div>
  </div>
</section>

{/* ================= HELP MODAL ================= */}
<section
  id="Help"
  className="py-32 px-10text-center text-[#98A1BC]"
>
  <AnimatePresence>
    {helpOpen && (
      <motion.div
        key="help-backdrop"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm"
        onClick={() => {
          setHelpOpen(false);
          setHelpTab("usage");
        }}
      >
        <motion.div
          key="help-modal"
          initial={{ scale: 0.92, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.92, opacity: 0 }}
          transition={{ duration: 0.25, ease: "easeOut" }}
          onClick={(e) => e.stopPropagation()}
          className="w-full max-w-4xl rounded-2xl bg-purple/10 p-10 text-[#98A1BC] shadow-2xl"
        >
          {/* HEADER */}
          <div className="mb-8 flex justify-between items-center">
            <h2 className="text-3xl font-bold text-white">
              Help & Support
            </h2>
            <button
              onClick={() => {
                setHelpOpen(false);
                setHelpTab("usage");
              }}
              className="text-white/60 hover:text-white text-2xl"
              aria-label="Close help modal"
            >
              ✕
            </button>
          </div>

          {/* TAB BUTTONS */}
          <div className="mb-10 flex gap-6">
            <button
              onClick={() => setHelpTab("usage")}
              className={`px-6 py-3 rounded-xl font-semibold transition ${
                helpTab === "usage"
                  ? "bg-white/10 text-white"
                  : "bg-[#0f0f17] text-[#98A1BC] hover:bg-white/10"
              }`}
            >
              How to Use
            </button>

            <button
              onClick={() => setHelpTab("complaint")}
              className={`px-6 py-3 rounded-xl font-semibold transition ${
                helpTab === "complaint"
                  ? "bg-white/10 text-white"
                  : "bg-[#0f0f17] text-[#98A1BC] hover:bg-white/10"
              }`}
            >
              Complaint Box
            </button>
          </div>

          {/* TAB CONTENT */}
          <div className="min-h-[240px]">
            {/* ===== HOW TO USE ===== */}
            {helpTab === "usage" && (
              <motion.div
                key="usage"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 10 }}
                transition={{ duration: 0.2 }}
              >
                <h3 className="text-2xl font-semibold mb-4 text-white">
                  How to Use the Application
                </h3>
                <ul className="space-y-3 text-lg leading-relaxed">
                  <li>• Allow camera access when prompted.</li>
                  <li>• Keep your hand clearly visible in the frame.</li>
                  <li>• Perform signs slowly and steadily.</li>
                  <li>• Avoid cluttered or low-light backgrounds.</li>
                  <li>• Use the Speak button to hear translated text.</li>
                  <li>
                    • This system assists communication and does not replace
                    professional interpreters.
                  </li>
                </ul>
              </motion.div>
            )}

            {/* ===== COMPLAINT BOX ===== */}
            {helpTab === "complaint" && (
              <motion.div
                key="complaint"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 10 }}
                transition={{ duration: 0.2 }}
              >
                <h3 className="text-2xl font-semibold mb-4 text-white">
                  Feedback & Complaints
                </h3>

                <p className="mb-4 text-lg">
                  Facing an issue or have suggestions? Share your feedback below.
                </p>

                <textarea
                  rows={5}
                  placeholder="Describe your issue or feedback..."
                  className="w-full rounded-xl bg-[#0f0f17] border border-white/10 p-4 text-white placeholder:text-white/40 focus:outline-none focus:ring-2 focus:ring-[#50577A]"
                />

                <button
                  className="mt-5 rounded-xl bg-white/7 px-6 py-3 text-white font-semibold hover:bg-[#0f0f17] transition"
                >
                  Submit
                </button>
              </motion.div>
            )}
          </div>
        </motion.div>
      </motion.div>
    )}
  </AnimatePresence>
</section>

      {/* FOOTER */}
      <footer className="py-8 text-center text-sm opacity-120 text-[#98A1BC]">
        © 2025 Sign Language Translator. All rights reserved.
      </footer>

    </div>
  );
}


  /*return (
    <div className="min-h-screen w-full bg-gradient-to-b from-[#05070c] to-[#0b1220] text-white">
      
      <header className="text-center py-16">
        <h1 className="text-6xl font-extrabold">
          Sign Language Translator
        </h1>
        <p className="mt-6 text-xl text-white/70">
          Real-time · Stable · Speech-enabled
        </p>
      </header>

      <main className="max-w-[1600px] mx-auto px-12">
        <div className="grid grid-cols-2 gap-16 items-start">

          <div className="flex justify-center">
            <WebcamPanel ws={ws} />
          </div>

          {/* ===== RIGHT : OUTPUT ===== 
          <div className="flex justify-center">
            <div className="w-full max-w-xl">
              <OutputPanel symbol={symbol} text={text} />
            </div>
          </div>

        </div>
      </main>
    </div>
  );
}
        {/* ============
<section
  id="Help"
  className="py-32 px-10 text-center text-[#98A1BC]"
>
  <motion.h2
    initial={{ opacity: 0, y: 20 }}
    whileInView={{ opacity: 1, y: 0 }}
    viewport={{ once: true }}
    transition={{ duration: 0.6 }}
    className="text-6xl font-bold mb-10 text-white"
  >
    Contact Me
  </motion.h2>

  <motion.p
    initial={{ opacity: 0 }}
    whileInView={{ opacity: 1 }}
    viewport={{ once: true }}
    transition={{ delay: 0.2 }}
    className="mb-12 text-xl"
  >
    Let’s connect and build something meaningful.
  </motion.p>

  <div className="flex justify-center gap-20 text-3xl">
    
    <motion.a
      whileHover={{ scale: 1.25 }}
      whileTap={{ scale: 0.9 }}
      href="mailto:anuushka27@gmail.com"
      aria-label="Email"
      className="hover:text-white transition"
    >
      <Mail size={36} />
    </motion.a>


    <motion.a
      whileHover={{ scale: 1.25 }}
      whileTap={{ scale: 0.9 }}
      href="https://github.com/anuushka-dev"
      target="_blank"
      rel="noopener noreferrer"
      aria-label="GitHub"
      className="hover:text-white transition"
    >
      <Github size={36} />
    </motion.a>

    <motion.a
      whileHover={{ scale: 1.25 }}
      whileTap={{ scale: 0.9 }}
      href="https://www.linkedin.com/in/YOUR-LINKEDIN"
      target="_blank"
      rel="noopener noreferrer"
      aria-label="LinkedIn"
      className="hover:text-white transition"
    >
      <Linkedin size={36} />
    </motion.a>
  </div>
</section>
*/
