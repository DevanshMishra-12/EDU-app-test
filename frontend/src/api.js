export async function getDashboard() {
  const response = await fetch("/api/dashboard");
  return handleResponse(response);
}

export async function processPdf(files) {
  const formData = new FormData();
  Array.from(files).forEach((file) => formData.append("files", file));

  const response = await fetch("/api/process-pdf", {
    method: "POST",
    body: formData,
  });

  return handleResponse(response);
}

export async function submitQuiz(chapterIndex, answers) {
  const response = await fetch("/api/quiz/submit", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      chapter_index: chapterIndex,
      answers,
    }),
  });

  return handleResponse(response);
}

export async function askQuestion(question) {
  const response = await fetch("/api/ask", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question }),
  });

  return handleResponse(response);
}

export async function searchTopic(query, mode = "Both", site = "") {
  const response = await fetch("/api/web/search", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query, mode, site }),
  });

  return handleResponse(response);
}

export async function fetchWebContent(url) {
  const response = await fetch("/api/web/content", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ url }),
  });

  return handleResponse(response);
}

export async function askTopicQuestion(content, question) {
  const response = await fetch("/api/web/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ content, question }),
  });

  return handleResponse(response);
}

async function handleResponse(response) {
  let payload = {};
  const text = await response.text();
  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = { detail: text };
    }
  }

  if (!response.ok) {
    throw new Error(payload.detail || "Request failed.");
  }

  return payload;
}
