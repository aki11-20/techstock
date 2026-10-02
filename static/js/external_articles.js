console.log("external_articles.js が読み込まれました");

const searchForm = document.getElementById("search-form");
const searchButton = document.getElementById("search-button");
const searchResults = document.getElementById("search-results");
const previousButton = document.getElementById("previous-button");
const nextButton = document.getElementById("next-button");
const currentPageElement = document.getElementById("current-page");

let currentPage = 1;
const perPage = 10;

function searchArticles() {
  searchButton.disabled = true;
  searchButton.textContent = "検索中...";
  previousButton.disabled = true;
  nextButton.disabled = true;

  const keyword = document.getElementById("keyword").value;
  const topDays = document.getElementById("top-days").value;
  let url = `/api/external-articles?q=${encodeURIComponent(keyword)}&page=${currentPage}&per_page=${perPage}`;

  if (topDays) {
    url = `${url}&top=${topDays}`;
  }

  console.log(url);

  fetch(url)
    .then(function (response) {
      return response.json().then(function (data) {
        return {
          ok: response.ok,
          data: data,
        };
      });
    })
    .then(function (result) {
      searchResults.textContent = "";

      if (!result.ok) {
        searchResults.textContent = result.data.message;
        nextButton.disabled = true;
        return;
      }
      if (result.data.articles.length === 0) {
        searchResults.textContent = "該当する記事がありません。";
        nextButton.disabled = true;
        return;
      }

      previousButton.disabled = currentPage === 1;

      if (result.data.articles.length < perPage) {
        nextButton.disabled = true;
      } else {
        nextButton.disabled = false;
      }

      result.data.articles.forEach(function (article) {
        const articleElement = document.createElement("div");

        const titleElement = document.createElement("h2");
        titleElement.textContent = article.title;

        const authorElement = document.createElement("p");
        authorElement.textContent = `著者: ${article.author_name}`;

        const idElement = document.createElement("p");
        idElement.textContent = `外部記事ID: ${article.external_article_id}`;

        const descriptionElement = document.createElement("p");
        descriptionElement.textContent = article.description ?? "概要なし";

        const tagsElement = document.createElement("p");
        tagsElement.textContent = `タグ: ${article.tags.join(", ")}`;

        const publishedAtElement = document.createElement("p");
        publishedAtElement.textContent = `公開日時: ${article.published_at ?? "不明"}`;

        const linkElement = document.createElement("a");
        linkElement.href = article.url;
        linkElement.textContent = "記事を開く";
        linkElement.target = "_blank";
        linkElement.rel = "noopener noreferrer";

        if (article.cover_image_url) {
          const imageElement = document.createElement("img");
          imageElement.src = article.cover_image_url;
          imageElement.alt = article.title;

          articleElement.appendChild(imageElement);
        }

        const saveButton = document.createElement("button");
        saveButton.type = "button";

        if (article.is_saved) {
          saveButton.textContent = "保存済み";
          saveButton.disabled = true;
        } else {
          saveButton.textContent = "保存";
        }

        const messageElement = document.createElement("p");

        saveButton.addEventListener("click", function () {
          saveButton.disabled = true;
          saveButton.textContent = "保存中...";

          const saveUrl = `/api/external-articles/${article.external_article_id}/save`;

          fetch(saveUrl, {
            method: "POST",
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
              if (result.ok) {
                messageElement.textContent = result.data.message;
                saveButton.disabled = true;
                saveButton.textContent = "保存済み";
              } else {
                messageElement.textContent = result.data.message;
                saveButton.disabled = false;
                saveButton.textContent = "保存";
              }
            })
            .catch(function (error) {
              console.error(error);
              messageElement.textContent = "保存時に通信エラーが発生しました。";
              saveButton.disabled = false;
              saveButton.textContent = "保存";
            });
        });

        articleElement.appendChild(saveButton);
        articleElement.appendChild(messageElement);

        articleElement.appendChild(titleElement);
        articleElement.appendChild(authorElement);
        articleElement.appendChild(idElement);
        articleElement.appendChild(descriptionElement);
        articleElement.appendChild(tagsElement);
        articleElement.appendChild(publishedAtElement);
        articleElement.appendChild(linkElement);

        searchResults.appendChild(articleElement);
      });
    })
    .catch(function (error) {
      console.error(error);
      searchResults.textContent =
        "通信エラーが発生しました。時間をおいて再度お試しください。";

      previousButton.disabled = true;
      nextButton.disabled = true;
    })
    .finally(function () {
      searchButton.disabled = false;
      searchButton.textContent = "検索";
    });
}

searchForm.addEventListener("submit", function (event) {
  event.preventDefault();

  currentPage = 1;
  previousButton.disabled = true;
  currentPageElement.textContent = `${currentPage}ページ目`;

  searchArticles();
});

nextButton.addEventListener("click", function () {
  currentPage = currentPage + 1;
  previousButton.disabled = false;
  currentPageElement.textContent = `${currentPage}ページ目`;

  searchArticles();
});

previousButton.addEventListener("click", function () {
  if (currentPage > 1) {
    currentPage = currentPage - 1;

    if (currentPage === 1) {
      previousButton.disabled = true;
    }

    currentPageElement.textContent = `${currentPage}ページ目`;

    searchArticles();
  }
});
