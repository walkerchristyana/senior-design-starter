const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const log = document.getElementById("chat-log");


// puts the message on the screen :)
function appendMessage(role, text) {
  const div = document.createElement("div");

  div.className = `msg ${role}`;
  div.textContent = text;

  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
}


// grabs the old messages when the page reloads :3
async function loadHistory() {
  try {
    const res = await fetch("/api/history");

    if (!res.ok) {
      console.error("Could not load conversation history.");
      return;
    }

    const data = await res.json();

    // clear it first so nothing doubles >.<
    log.innerHTML = "";

    // bring all the saved messages back :)
    data.history.forEach((message) => {
      appendMessage(message.role, message.content);
    });

  } catch (error) {
    console.error("Error loading conversation history:", error);
  }
}


// sends the new message to Flask :3
form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const message = input.value.trim();

  // no empty messages pls >.<
  if (!message) {
    return;
  }

  // show my message right away :)
  appendMessage("user", message);

  input.value = "";
  input.disabled = true;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: message,
      }),
    });

    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));

      appendMessage(
        "assistant",
        `Error: ${errorData.error || res.statusText}`
      );

      return;
    }

    const data = await res.json();

    // show the bot response :)
    appendMessage("assistant", data.reply);

    // TODO (HW1, "token-count display"): if you pick this feature,
    // read a token count from data and render it in the UI.

  } catch (error) {
    appendMessage(
      "assistant",
      `Error: ${error.message}`
    );

  } finally {
    // unlock the text box again :3
    input.disabled = false;
    input.focus();
  }
});


// reload the convo when the page opens :)
loadHistory();