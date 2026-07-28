const dateInput = document.getElementById("delivery_date");

if (dateInput) {
    const today = new Date();

    // Earliest allowed date = 3 days from today
    today.setDate(today.getDate() + 3);

    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, "0");
    const day = String(today.getDate()).padStart(2, "0");

    dateInput.min = `${year}-${month}-${day}`;
}