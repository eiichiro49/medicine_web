const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const loading = document.getElementById('loading');
const resultCard = document.getElementById('resultCard');
const resultTitle = document.getElementById('resultTitle');
const resultUrl = document.getElementById('resultUrl');
const resultContent = document.getElementById('resultContent');

// Handle Enter key
searchInput.addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        performSearch();
    }
});

async function performSearch() {
    const query = searchInput.value.trim();
    if (!query) return;

    // UI Updates
    resultCard.classList.remove('show');
    setTimeout(() => {
        resultCard.classList.add('hidden');
        loading.classList.remove('hidden');
        searchBtn.disabled = true;
        searchInput.disabled = true;
    }, 300);

    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();

        loading.classList.add('hidden');
        searchBtn.disabled = false;
        searchInput.disabled = false;

        if (data.success) {
            resultTitle.textContent = `「${query}」の検索結果`;
            resultUrl.href = data.url;
            resultUrl.classList.remove('hidden');
            
            // Format the raw text roughly for better readability
            resultContent.innerHTML = formatTextToHTML(data.text);
            
            resultCard.classList.remove('hidden');
            // Trigger animation
            setTimeout(() => {
                resultCard.classList.add('show');
            }, 10);
        } else {
            resultTitle.textContent = 'エラー';
            resultUrl.classList.add('hidden');
            resultContent.innerHTML = `<p style="color: #ef4444;">${data.message}</p>`;
            resultCard.classList.remove('hidden');
            setTimeout(() => {
                resultCard.classList.add('show');
            }, 10);
        }
    } catch (error) {
        loading.classList.add('hidden');
        searchBtn.disabled = false;
        searchInput.disabled = false;
        
        resultTitle.textContent = '通信エラー';
        resultUrl.classList.add('hidden');
        resultContent.innerHTML = `<p style="color: #ef4444;">サーバーとの通信に失敗しました。時間をおいて再試行してください。</p>`;
        resultCard.classList.remove('hidden');
        setTimeout(() => {
            resultCard.classList.add('show');
        }, 10);
    }
}

// Simple heuristic to format plaintext medical info into sections
function formatTextToHTML(text) {
    if (!text) return '';
    
    // Replace specific section headers to bold bullet points or actual HTML headers
    const sections = ['概説', '作用', '特徴', '注意', '効能', '用法', '副作用'];
    let formattedText = text;

    sections.forEach(sec => {
        // e.g " 概説 " -> "<h3>概説</h3>"
        const regex = new RegExp(`\\s+${sec}\\s+`, 'g');
        formattedText = formattedText.replace(regex, `<h3>【${sec}】</h3><p>`);
    });

    // Formatting 【】 blocks common in the text
    formattedText = formattedText.replace(/【(.+?)】/g, '<strong>【$1】</strong><br>');

    // Optional: make punctuation look like paragraphs or lists
    formattedText = formattedText.replace(/。/g, '。<br><br>');
    
    // Clean up excessive breaks
    formattedText = formattedText.replace(/(<br>\s*){3,}/g, '<br><br>');

    return formattedText;
}
