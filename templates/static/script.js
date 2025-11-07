
let positivePercentage =0, negativePercentage =0, neutralPercentage =0
let circularProgress = document.querySelectorAll(".circular-progress");
let progressValue = document.querySelectorAll(".progress-value");

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("urlForm").onsubmit = function (event) {
    event.preventDefault();
    var video_url = document.getElementById("video_url").value;
    fetch("/get_comments", {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: "video_url=" + encodeURIComponent(video_url),
    })
      .then((response) => response.json())
      .then((data) => {
        var commentsDiv = document.getElementById("comments");
        var sentimentSummaryDiv = document.getElementById("sentimentSummary");
        commentsDiv.innerHTML = "";
        sentimentSummaryDiv.innerHTML = "";

        var sentimentCounts = {
          Positive: 0,
          Negative: 0,
          Neutral: 0,
        };

        data.forEach((comment) => {
          // var commentElement = document.createElement("p");
          // commentElement.textContent = `Commenter: ${comment.Commenter}, Comment: ${comment.commentText}, Sentiment: ${comment.Sentiment}`;
          // commentsDiv.appendChild(commentElement);
           
          // Count sentiments
          if (comment.Sentiment in sentimentCounts) {
            sentimentCounts[comment.Sentiment]++;
          }
        });

    const  totalComments = data.length;
         positivePercentage = (
          (sentimentCounts.Positive / totalComments) *
          100
        ).toFixed(2);
         negativePercentage = (
          (sentimentCounts.Negative / totalComments) *
          100
        ).toFixed(2);
         neutralPercentage = (
          (sentimentCounts.Neutral / totalComments) *
          100
        ).toFixed(2);

        
      })
      .catch((error) => console.error("Error:", error));
  };
  
  

  const speed = 30;

  circularProgress.forEach((element, i) => {
    let mood = element.classList.item(1);
    let progressEndValue = 0;

    if (mood === "positive") {
      progressEndValue = positivePercentage;
    } else if (mood === "negative") {
      progressEndValue = negativePercentage;
    } else {
      progressEndValue = neutralPercentage;
    }

    let progressStartValue = 0;

    let progress = setInterval(() => {
      if (progressStartValue < progressEndValue) {
        progressStartValue++;
        progressValue[i].textContent = `${progressStartValue}%`;
        element.style.background = `conic-gradient(#7d2ae8 ${
          progressStartValue * 3.6
        }deg, #ededed 0deg)`;
      } else {
        clearInterval(progress);
      }
    }, speed);
  });
});
