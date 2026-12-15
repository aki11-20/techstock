const searchForm = document.getElementById("search-form");
const searchButton = document.getElementById("search-button");
const searchResults = document.getElementById("search-results");
const previousButton = document.getElementById("previous-button");
const nextButton = document.getElementById("next-button");
const currentPageElement = document.getElementById("current-page");

let currentPage = 1;
let isSearching = false;
let searchConditions = null;

const perPage = 10;

function isSafeHttpUrl(value) {
  if (typeof value !== "string" || !value) {
    return false;
  }

  if (/[\s\u0000-\u001f\u007f\\]/u.test(value)) {
    return false;
  }

  try {
    const url = new URL(value);

    return (
      ["http:", "https:"].includes(url.protocol) &&
      Boolean(url.hostname) &&
      !url.username &&
      !url.password
    );
  } catch {
    return false;
  }
}

function createTextElement(tagName, text, className = "") {
  const element = document.createElement(tagName);

  element.textContent = text;

  if (className) {
    element.className = className;
  }

  return element;
}

function showSearchMessage(message) {
  searchResults.replaceChildren(
    createTextElement("p", message, "search-message"),
  );
}

async function saveArticle(article, saveButton, messageElement) {
  if (saveButton.disabled) {
    return;
  }

  saveButton.disabled = true;
  saveButton.textContent = "保存中...";
  messageElement.textContent = "";

  try {
    const response = await fetch(
      `/api/external-articles/${article.external_article_id}/save`,
      {
        method: "POST",
      },
    );

    const data = await response.json();

    messageElement.textContent = data.message;

    if (response.ok || response.status === 409) {
      saveButton.textContent = "保存済み";
      article.is_saved = true;
    } else {
      saveButton.disabled = false;
      saveButton.textContent = "保存";
    }
  } catch (error) {
    console.error(error);

    messageElement.textContent = "保存時に通信エラーが発生しました。";

    saveButton.disabled = false;
    saveButton.textContent = "保存";
  }
}

function createArticleCard(article) {
  const articleElement = document.createElement("article");
  articleElement.className = "external-article-card";

  if (isSafeHttpUrl(article.cover_image_url)) {
    const imageElement = document.createElement("img");

    imageElement.src = article.cover_image_url;
    imageElement.alt = article.title;
    imageElement.className = "article-cover";
    imageElement.loading = "lazy";

    articleElement.appendChild(imageElement);
  }

  const contentElement = document.createElement("div");
  contentElement.className = "article-content";

  contentElement.append(
    createTextElement("h2", article.title, "article-title"),
    createTextElement("p", `著者: ${article.author_name}`, "article-author"),
    createTextElement(
      "p",
      `外部記事ID: ${article.external_article_id}`,
      "article-id",
    ),
    createTextElement(
      "p",
      article.description ?? "概要なし",
      "article-description",
    ),
    createTextElement("p", `タグ: ${article.tags.join(", ")}`, "article-tags"),
    createTextElement(
      "p",
      `公開日時: ${article.published_at ?? "不明"}`,
      "article-date",
    ),
  );

  const actionsElement = document.createElement("div");
  actionsElement.className = "article-actions";

  if (isSafeHttpUrl(article.url)) {
    const linkElement = document.createElement("a");

    linkElement.href = article.url;
    linkElement.textContent = "記事を開く";
    linkElement.target = "_blank";
    linkElement.rel = "noopener noreferrer";
    linkElement.className = "article-link";

    actionsElement.appendChild(linkElement);
  }

  const saveButton = document.createElement("button");

  saveButton.type = "button";
  saveButton.className = "save-button";
  saveButton.textContent = article.is_saved ? "保存済み" : "保存";
  saveButton.disabled = article.is_saved;

  const messageElement = createTextElement("p", "", "article-message");

  messageElement.setAttribute("role", "status");

  saveButton.addEventListener("click", function () {
    saveArticle(article, saveButton, messageElement);
  });

  actionsElement.appendChild(saveButton);

  contentElement.append(actionsElement, messageElement);
  articleElement.appendChild(contentElement);

  return articleElement;
}

async function searchArticles() {
  if (isSearching || !searchConditions) {
    return;
  }

  isSearching = true;

  searchButton.disabled = true;
  searchButton.textContent = "検索中...";
  previousButton.disabled = true;
  nextButton.disabled = true;

  showSearchMessage("記事を検索しています...");

  const params = new URLSearchParams({
    q: searchConditions.keyword,
    page: String(currentPage),
    per_page: String(perPage),
  });

  if (searchConditions.topDays) {
    params.set("top", searchConditions.topDays);
  }

  try {
    const response = await fetch(`/api/external-articles?${params.toString()}`);

    const data = await response.json();

    if (!response.ok) {
      showSearchMessage(data.message ?? "記事の取得に失敗しました。");
      return;
    }

    if (data.articles.length === 0) {
      showSearchMessage("該当する記事がありません。");
      return;
    }

    const fragment = document.createDocumentFragment();

    data.articles.forEach(function (article) {
      fragment.appendChild(createArticleCard(article));
    });

    searchResults.replaceChildren(fragment);

    nextButton.disabled = data.articles.length < perPage;
  } catch (error) {
    console.error(error);

    showSearchMessage(
      "通信エラーが発生しました。時間をおいて再度お試しください。",
    );
  } finally {
    isSearching = false;

    searchButton.disabled = false;
    searchButton.textContent = "検索";

    previousButton.disabled = currentPage === 1;

    currentPageElement.textContent = `${currentPage}ページ目`;
  }
}

searchForm.addEventListener("submit", function (event) {
  event.preventDefault();

  if (isSearching) {
    return;
  }

  searchConditions = {
    keyword: document.getElementById("keyword").value.trim(),
    topDays: document.getElementById("top-days").value,
  };

  currentPage = 1;

  searchArticles();
});

nextButton.addEventListener("click", function () {
  if (isSearching || nextButton.disabled || !searchConditions) {
    return;
  }

  currentPage += 1;

  searchArticles();
});

previousButton.addEventListener("click", function () {
  if (isSearching || currentPage <= 1 || !searchConditions) {
    return;
  }

  currentPage -= 1;

  searchArticles();
});
