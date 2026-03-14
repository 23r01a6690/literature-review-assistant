from flask import Flask, render_template, request
import requests
import xml.etree.ElementTree as ET
import nltk
from nltk.tokenize import sent_tokenize

app = Flask(__name__)

# NLP summarization using NLTK
def summarize(text):

    sentences = sent_tokenize(text)

    if len(sentences) >= 2:
        return sentences[0] + " " + sentences[1]
    elif len(sentences) == 1:
        return sentences[0]
    else:
        return text[:200]


# search research papers
def search_papers(query):

    url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results=10"

    response = requests.get(url)

    root = ET.fromstring(response.content)

    papers = []

    for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):

        title = entry.find("{http://www.w3.org/2005/Atom}title").text.strip()
        summary = entry.find("{http://www.w3.org/2005/Atom}summary").text.strip()
        link = entry.find("{http://www.w3.org/2005/Atom}id").text.strip()

        scholar_link = f"https://scholar.google.com/scholar?q={title}"
        ieee_link = f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={title}"

        papers.append({
            "title": title,
            "summary": summarize(summary),
            "link": link,
            "scholar": scholar_link,
            "ieee": ieee_link
        })

    return papers


@app.route("/", methods=["GET","POST"])
def home():

    papers = []

    if request.method == "POST":

        query = request.form["query"]

        papers = search_papers(query)

    return render_template("index.html", papers=papers)


if __name__ == "__main__":
    app.run(debug=True)