// Synthetic data only. Run with a fresh, disposable browser profile.
const result = document.createElement("output")
document.body.append(result)
function check(condition, message) {
  if (!condition) {
    result.textContent = "FAILED " + message
    throw Error(message)
  }
}
const price = document.querySelector("#price")
const summary = document.querySelector("summary")
check(document.documentElement.scrollWidth <= innerWidth, "overflow")
check(document.querySelector("details").open === (innerWidth >= 768), "panel")
if (!sessionStorage.getItem("reload")) {
  if (!summary.parentElement.open) summary.click()
  price.click()
  check(price.checked && summary.textContent.includes("1"), "selection")
  sessionStorage.setItem("reload", "true")
  location.reload()
} else {
  check(price.checked, "reload")
  switchUser("bob")
  check(!price.checked, "account isolation")
  localStorage.setItem("demo:legacy", "{")
  switchUser("legacy")
  check(!price.checked, "invalid preferences")
  switchUser("alice")
  check(price.checked, "restoration")
  document.querySelector("#clear").click()
  switchUser("alice")
  check(!price.checked && !loadFilters("alice").length, "clear")
  result.textContent = "PASS " + innerWidth
}
if (parent !== window && result.textContent) parent.postMessage(result.textContent, "*")
