"use strict";

const rowLimit = 24;
const rowLists = document.querySelectorAll("[data-row-list]");

function updateAddButton(list) {
    const type = list.id.slice(0, -"-rows".length);
    const addButton = document.querySelector(`[data-add="${type}"]`);
    addButton.disabled = list.children.length >= rowLimit;
    return addButton;
}

for (const list of rowLists) {
    updateAddButton(list);
}

document.addEventListener("click", (event) => {
    const addButton = event.target.closest("[data-add]");
    if (addButton) {
        const type = addButton.dataset.add;
        const list = document.getElementById(`${type}-rows`);
        if (list.children.length >= rowLimit) return;
        const template = document.getElementById(`${type}-template`);
        list.append(template.content.cloneNode(true));
        list.lastElementChild.querySelector("input, select").focus();
        updateAddButton(list);
    }

    const removeButton = event.target.closest("[data-remove]");
    if (removeButton) {
        const row = removeButton.closest(".observation");
        const list = row.parentElement;
        row.remove();
        updateAddButton(list).focus();
    }
});
