# ASL evaluation viewer

Use Node.js 22.12 or later and run `npm ci` followed by `npm run dev` here. The project reads the [saved evaluation](../Results/evaluation-output/per_class_accuracy.txt) at build time. Keep the repository structure intact.

Select a symbol to inspect its score and add it to the text builder. Use **SPACE** and **DEL** to edit the text. This is a manual demonstration. The [Python webcam interface](../README.md#local-recognition) is separate.

Run `npm test`, `npm run lint` and `npm run build` to check the client.

The [earlier React camera prototype](https://github.com/anuushka-dev/Sign-Language-Translator/tree/953d16dccea4a2961ead7398e835bc5b70c21d51/frontend) is preserved in Git history. Its camera panel expected a frame and a prediction from the server. The FastAPI service expects the client to send frames and returns a symbol. Use the Streamlit client for a local camera session.
