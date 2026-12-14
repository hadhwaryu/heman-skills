// Synthetic dashboard accounts only.
window.saveFilters = function (account, filters) {
  const key = "demo:" + account
  if (filters.length) window.localStorage.setItem(key, JSON.stringify(filters))
  else window.localStorage.removeItem(key)
}

window.loadFilters = function (account) {
  try {
    const filters = JSON.parse(window.localStorage.getItem("demo:" + account))
    return Array.isArray(filters) && filters.every(value => typeof value === "string")
      ? filters : []
  } catch {
    return []
  }
}
