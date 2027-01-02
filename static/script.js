const statusText = document.getElementById("status");
const loadForm = document.getElementById("load-form");
const askForm = document.getElementById("ask-form");

async function postJSON(path, data) {
    const response = await fetch(path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Something went wrong.");
    return result;
}

// Disable the button while a request is running
async function run(form, message, task) {
    const button = form.querySelector("button");
    if (button.disabled) return;
    button.disabled = true;
    statusText.textContent = message;
    try {
        await task();
        statusText.textContent = "";
    } catch (error) {
        statusText.textContent = error.message;
    }
    button.disabled = false;
}

function addMessage(text, type) {
    const box = document.createElement("div");
    box.className = type;
    box.textContent = text;
    document.getElementById("messages").appendChild(box);
    box.scrollIntoView({ behavior: "smooth" });
    return box;
}

// First page: load the repository, then open the chat page
if (loadForm) {
    loadForm.addEventListener("submit", (event) => {
        event.preventDefault();
        run(loadForm, "Reading the repository...", async () => {
            await postJSON("/index", { url: document.getElementById("repo-url").value });
            window.location.href = "/chat";
        });
    });
}

// Chat page: ask as many questions as you like
if (askForm) {
    askForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const input = document.getElementById("question");
        const question = input.value.trim();
        if (!question || askForm.querySelector("button").disabled) return;
        document.getElementById("greeting").hidden = true;
        addMessage(question, "user");
        input.value = "";
        const dots = document.createElement("div");
        dots.className = "bot typing";
        dots.setAttribute("aria-label", "Thinking");
        dots.innerHTML = "<span></span><span></span><span></span>";
        document.getElementById("messages").appendChild(dots);
        dots.scrollIntoView({ behavior: "smooth" });
        run(askForm, "", async () => {
            let result;
            try {
                result = await postJSON("/ask", { question });
            } finally {
                dots.remove(); // remove the animation on success or failure
            }
            const box = addMessage(`${result.answer}\n\nRetrieved sources:`, "bot");
            const repoUrl = document.querySelector("header a").href;
            for (const source of result.sources) {
                const path = source.path.split("/").map(encodeURIComponent).join("/");
                const link = document.createElement("a");
                // HEAD means the repository's default branch
                link.href = `${repoUrl}/blob/HEAD/${path}#L${source.start_line}-L${source.end_line}`;
                link.target = "_blank";
                link.rel = "noopener";
                link.textContent = `${source.path}, lines ${source.start_line}-${source.end_line}`;
                box.append("\n", link);
            }
        });
    });
}

// Clicking a suggested question asks it
document.querySelectorAll(".chips button").forEach((chip) => {
    chip.addEventListener("click", () => {
        document.getElementById("question").value = chip.textContent;
        askForm.requestSubmit();
    });
});
