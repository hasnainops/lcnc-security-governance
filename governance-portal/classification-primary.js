(function (root) {
  function classificationPrimary(state) {
    return state?.ml_classification_status === "assessed"
      ? state.suggested_classification
      : (state?.ml_classification_status || "Current evidence unavailable");
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { classificationPrimary };
  } else {
    root.classificationPrimary = classificationPrimary;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
