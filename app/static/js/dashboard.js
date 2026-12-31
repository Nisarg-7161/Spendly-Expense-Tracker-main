const INCOME_CATEGORIES = [
  "Salary",
  "Parents",
  "Freelance",
  "Sale",
  "Grants",
  "Gift",
  "Interest",
  "Other",
];

const EXPENSE_CATEGORIES = [
  "Food",
  "Transportation",
  "Bills",
  "Utilities",
  "Shopping",
  "Entertainment",
  "Health",
  "Education",
  "Beauty",
  "Car",
  "Sports",
  "Tax",
  "Other",
];

function populateCategories(type) {
  const select = document.getElementById("categorySelect");
  if (!select) return;

  const list = type === "Income" ? INCOME_CATEGORIES : EXPENSE_CATEGORIES;
  select.innerHTML = '<option value="" selected disabled>Select category...</option>';
  list.forEach((cat) => {
    const opt = document.createElement("option");
    opt.value = cat;
    opt.textContent = cat;
    select.appendChild(opt);
  });
}

async function deleteTransaction(txId) {
  if (!confirm("Delete this transaction? Your linked account balance will be updated.")) {
    return;
  }
  try {
    const res = await fetch(`/delete-expense/${txId}`, { method: "POST" });
    const data = await res.json();
    if (data.success) {
      window.location.reload();
    } else {
      alert(data.message || "Could not delete transaction.");
    }
  } catch (err) {
    console.error(err);
    alert("Network error while deleting transaction.");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const incomeRadio = document.getElementById("incomeRadio");
  const expenseRadio = document.getElementById("expenseRadio");
  const form = document.getElementById("expenseForm");
  const errorBox = document.getElementById("txFormError");

  if (incomeRadio && expenseRadio) {
    const currentType = expenseRadio.checked ? "Expense" : "Income";
    populateCategories(currentType);

    incomeRadio.addEventListener("change", () => populateCategories("Income"));
    expenseRadio.addEventListener("change", () => populateCategories("Expense"));
  }

  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (errorBox) {
        errorBox.classList.add("d-none");
        errorBox.textContent = "";
      }

      const formData = new FormData(form);
      try {
        const res = await fetch("/add-expense", {
          method: "POST",
          body: formData,
        });
        const data = await res.json();
        if (data.success) {
          window.location.reload();
        } else if (errorBox) {
          errorBox.textContent = data.message || "Please check your inputs.";
          errorBox.classList.remove("d-none");
        }
      } catch (err) {
        console.error(err);
        if (errorBox) {
          errorBox.textContent = "Something went wrong. Please try again.";
          errorBox.classList.remove("d-none");
        }
      }
    });
  }
});
