async function generateTTS() {
    const text = document.getElementById("text").value;

    const res = await fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
    });

    const blob = await res.blob();
    document.getElementById("audio").src = URL.createObjectURL(blob);
}

// ---------------------------
// NEW: SUMMARIZER FUNCTION
// ---------------------------
async function summarize() {
    const text = document.getElementById("sumText").value;

    const res = await fetch("/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
    });

    const data = await res.json();
    document.getElementById("summaryOutput").innerText = data.summary;
}

// ---------------------------------------------------

async function resizeImage() {
    const fileInput = document.getElementById("imageInput");
    const width = document.getElementById("width").value;
    const height = document.getElementById("height").value;

    if (!fileInput.files.length) {
        alert("Please upload an image.");
        return;
    }

    const formData = new FormData();
    formData.append("image", fileInput.files[0]);
    formData.append("width", width);
    formData.append("height", height);

    const res = await fetch("/resize", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    if (data.success) {
        document.getElementById("resultImage").src = data.image_url;

        const dl = document.getElementById("downloadBtn");
        dl.href = data.image_url;

        document.getElementById("output").style.display = "block";
    }
}
