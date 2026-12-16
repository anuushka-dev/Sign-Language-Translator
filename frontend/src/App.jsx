import { useState } from "react";
import { ArrowUpRight, Hand, Undo2 } from "lucide-react";
import { appendSymbol } from "./builder.js";

const results = import.meta.env.ASL_RESULTS;
const repo = "https://github.com/anuushka-dev/Sign-Language-Translator";

export default function App() {
  const [selected, setSelected] = useState(results.find(row => row.symbol === "K"));
  const [text, setText] = useState("");

  function choose(row) {
    setSelected(row);
    setText(current => appendSymbol(current, row.symbol));
  }

  return (
    <div className="min-h-screen bg-[#131423] text-[#f2f1ff]">
      <main className="mx-auto max-w-6xl px-5 pb-16 sm:px-10">
        <nav className="flex flex-wrap items-center justify-between gap-4 border-b border-white/15 py-6 text-sm">
          <a className="flex items-center gap-2 font-semibold" href="https://anushkadev.vercel.app/sign-language">
            <Hand size={20} className="text-teal-300" /> Anushka · Computer vision
          </a>
          <a href={repo} className="inline-flex items-center gap-1 text-teal-200 hover:underline">
            Source code <ArrowUpRight size={16} />
          </a>
        </nav>
        <header className="py-10 sm:py-16">
          <p className="mb-4 text-sm font-semibold uppercase tracking-widest text-teal-300">Model evaluation</p>
          <h1 className="text-4xl font-semibold tracking-tight sm:text-6xl">ASL alphabet recognition</h1>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-slate-300">
            Explore how a model that combines hand images and landmarks performed
            on individual signs. Select a symbol to see its recorded accuracy and build a message.
          </p>
        </header>
        <div className="grid gap-5 lg:grid-cols-[1.3fr_1fr]">
          <section className="rounded-2xl border border-white/10 bg-[#1e2035] p-5 sm:p-8">
            <h2 className="mb-5 text-xl font-semibold">Try the alphabet</h2>
            <div className="grid grid-cols-4 gap-2 sm:grid-cols-7">
              {results.map(row => (
                <button key={row.symbol} onClick={() => choose(row)}
                  aria-pressed={selected.symbol === row.symbol}
                  className="min-h-13 cursor-pointer rounded-lg bg-white/8 text-sm font-semibold hover:bg-white/15 focus-visible:outline-2 focus-visible:outline-offset-2 aria-pressed:bg-teal-200 aria-pressed:text-slate-950">
                  {row.symbol}
                </button>
              ))}
            </div>
            <p className="mt-5 text-sm leading-relaxed text-slate-300">
              Use SPACE to separate words and DEL to remove a character.
              This manual demo uses saved results and never opens your camera.
            </p>
          </section>
          <section className="flex flex-col gap-5 rounded-2xl border border-white/10 bg-[#1e2035] p-5 sm:p-8">
            <div aria-live="polite">
              <h2 className="text-xl font-semibold">Accuracy for {selected.symbol}</h2>
              <p className="mt-3 text-5xl font-semibold tabular-nums text-teal-200">
                {(selected.score * 100).toFixed(2)}%
              </p>
              <p className="mt-3 text-sm leading-relaxed text-slate-300">
                Share of samples labeled {selected.symbol} that the model classified correctly in the saved evaluation.
              </p>
            </div>
            <div className="mt-auto border-t border-white/15 pt-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="font-semibold">Your message</h2>
                <button onClick={() => setText("")} disabled={!text}
                  className="flex cursor-pointer items-center gap-1 text-sm text-teal-200 disabled:cursor-default disabled:opacity-50">
                  <Undo2 size={14} /> Clear
                </button>
              </div>
              <output className="block min-h-14 rounded-lg bg-[#131423] p-4 break-all whitespace-pre-wrap">
                {text || <span className="text-slate-400">Choose a symbol</span>}
              </output>
            </div>
          </section>
        </div>
        <footer className="mt-8 flex flex-wrap gap-x-8 gap-y-4 text-sm text-teal-200">
          <a className="hover:underline" href={repo + "/blob/main/Results/evaluation-output/confusion_matrix_normalized.png"}>Confusion matrix ↗</a>
          <a className="hover:underline" href={repo + "#local-recognition"}>Local webcam setup ↗</a>
          <a className="hover:underline" href={repo + "/issues"}>Report an issue ↗</a>
        </footer>
      </main>
    </div>
  );
}
