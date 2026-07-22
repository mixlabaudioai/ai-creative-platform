async function sendMessage() {

    const input = document.getElementById("chatInput");

    const chat = document.getElementById("chatWindow");

    const message = input.value;

    if (message.trim() === "")
        return;

    chat.innerHTML += `
        <div class="mb-3">
            <b>You:</b><br>${message}
        </div>
    `;

    input.value = "";

    const response = await fetch("/chat", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            message: message
        })

    });

    const data = await response.json();

    chat.innerHTML += `
        <div class="mb-3">
            <b>Assistant:</b><br>${data.response}
        </div>
    `;

    chat.scrollTop = chat.scrollHeight;

}