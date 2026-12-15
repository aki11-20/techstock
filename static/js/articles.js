const readButtons = document.querySelectorAll(".read-button");
const favoriteButtons = document.querySelectorAll(".favorite-button");

async function updateArticleStatus(button, type) {
  const articleId = button.dataset.articleId;
  const articleElement = button.closest(".saved-article-card");

  if (!articleElement || button.disabled) {
    return;
  }

  const messageElement = articleElement.querySelector(".article-message");

  const isReadType = type === "read";

  const fieldName = isReadType ? "is_read" : "is_favorite";
  const datasetKey = isReadType ? "isRead" : "isFavorite";
  const statusSelector = isReadType ? ".read-status" : ".favorite-status";

  const statusElement = articleElement.querySelector(statusSelector);

  const currentValue = button.dataset[datasetKey] === "true";
  const newValue = !currentValue;

  const originalButtonText = button.textContent;

  button.disabled = true;
  button.textContent = "更新中...";
  messageElement.textContent = "";

  try {
    const response = await fetch(`/api/articles/${articleId}/${type}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        [fieldName]: newValue,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      messageElement.textContent = data.message ?? "更新に失敗しました。";

      button.textContent = originalButtonText;
      return;
    }

    const updatedValue = data[fieldName];

    button.dataset[datasetKey] = String(updatedValue);
    statusElement.dataset.active = String(updatedValue);

    if (isReadType) {
      statusElement.textContent = updatedValue ? "既読" : "未読";

      button.textContent = updatedValue ? "未読にする" : "既読にする";
    } else {
      statusElement.textContent = updatedValue ? "お気に入り" : "未登録";

      button.textContent = updatedValue ? "お気に入り解除" : "お気に入りにする";
    }

    messageElement.textContent = data.message;
  } catch (error) {
    console.error(error);

    messageElement.textContent = "通信に失敗しました。";
    button.textContent = originalButtonText;
  } finally {
    button.disabled = false;
  }
}

readButtons.forEach(function (button) {
  button.addEventListener("click", function () {
    updateArticleStatus(button, "read");
  });
});

favoriteButtons.forEach(function (button) {
  button.addEventListener("click", function () {
    updateArticleStatus(button, "favorite");
  });
});
