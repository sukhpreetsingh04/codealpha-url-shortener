const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("long-url");
const shortenBtn = document.getElementById("shorten-btn");

const result = document.getElementById("result");
const shortUrlElement = document.getElementById("short-url");
const message = document.getElementById("message");
const copyBtn = document.getElementById("copy-btn");


form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const longUrl = urlInput.value.trim();

    result.classList.add("hidden");
    message.textContent = "";

    shortenBtn.disabled = true;
    shortenBtn.textContent = "Shortening...";

    try {

        const response = await fetch("/api/shorten", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                url: longUrl
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong");
        }

        // Display shortened URL
        shortUrlElement.textContent = data.short_url;
        shortUrlElement.href = data.short_url;

        result.classList.remove("hidden");

    } catch (error) {

        message.textContent = error.message;

    } finally {

        shortenBtn.disabled = false;
        shortenBtn.textContent = "Shorten URL";

    }

});

copyBtn.addEventListener("click", async () => {

    const shortUrl = shortUrlElement.textContent;

    try {
        await navigator.clipboard.writeText(shortUrl);

        copyBtn.textContent = "Copied!";

        setTimeout(() => {
            copyBtn.textContent = "Copy";
        }, 2000);

    } catch (error) {
        message.textContent = "Unable to copy URL. Please copy it manually.";
    }

});