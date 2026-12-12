document.addEventListener("DOMContentLoaded", function () {

    const analyseButton = document.getElementById("analyseButton");
    const resetButton = document.getElementById("resetAnalysis");

    const placeholder = document.getElementById("analysisPlaceholder");
    const results = document.getElementById("analysisResults");

    if (!analyseButton || !resetButton) {
        return;
    }

    // Display sample analysis
    analyseButton.addEventListener("click", function () {

        placeholder.style.display = "none";
        results.classList.add("show");

    });

    // Reset the demonstration
    resetButton.addEventListener("click", function () {

        results.classList.remove("show");
        placeholder.style.display = "block";

    });

});