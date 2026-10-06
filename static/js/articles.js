console.log("articles.js が読み込まれました");

const readButtons = document.querySelectorAll(".read-button");
const favoriteButtons = document.querySelectorAll(".favorite-button");

console.log(readButtons);
console.log(favoriteButtons);

readButtons.forEach(function (button) {
  button.addEventListener("click", function () {
    const articleId = button.dataset.articleId;
    const articleElement = button.closest("div");
    const readStatus = articleElement.querySelector(".read-status");
    const isRead = button.dataset.isRead === "true";
    const newIsRead = !isRead;

    console.log(articleId);
    console.log(isRead);
    console.log(newIsRead);
    console.log(readStatus);

    button.disabled = true;

    fetch(`/api/articles/${articleId}/read`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        is_read: newIsRead,
      }),
    })
      .then(function (response) {
        return response.json().then(function (data) {
          return {
            ok: response.ok,
            data: data,
          };
        });
      })
      .then(function (result) {
        console.log(result);

        if (!result.ok) {
          alert(result.data.message);
          return;
        }

        readStatus.textContent = result.data.is_read ? "既読" : "未読";
        button.textContent = result.data.is_read ? "未読にする" : "既読にする";
        button.dataset.isRead = result.data.is_read ? "true" : "false";
      })
      .catch(function (error) {
        console.error(error);
        alert("通信に失敗しました");
      })
      .finally(function () {
        button.disabled = false;
      });
  });
});

favoriteButtons.forEach(function (button) {
  button.addEventListener("click", function () {
    const articleId = button.dataset.articleId;
    const isFavorite = button.dataset.isFavorite === "true";
    const newIsFavorite = !isFavorite;
    const articleElement = button.closest("div");
    const favoriteStatus = articleElement.querySelector(".favorite-status");

    console.log(articleId);
    console.log(isFavorite);
    console.log(newIsFavorite);
    console.log(favoriteStatus);

    button.disabled = true;

    fetch(`/api/articles/${articleId}/favorite`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        is_favorite: newIsFavorite,
      }),
    })
      .then(function (response) {
        return response.json().then(function (data) {
          return {
            ok: response.ok,
            data: data,
          };
        });
      })
      .then(function (result) {
        console.log(result);

        if (!result.ok) {
          alert(result.data.message);
          return;
        }

        favoriteStatus.textContent = result.data.is_favorite
          ? "お気に入り"
          : "未登録";
        button.dataset.isFavorite = result.data.is_favorite ? "true" : "false";
        button.textContent = result.data.is_favorite
          ? "お気に入り解除"
          : "お気に入りにする";
      })
      .catch(function (error) {
        console.error(error);
        alert("通信に失敗しました");
      })
      .finally(function () {
        button.disabled = false;
      });
  });
});
