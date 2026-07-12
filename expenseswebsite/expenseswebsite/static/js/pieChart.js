const renderChart = (data, labels) => {
  const ctx = document.getElementById('myChartPie').getContext('2d');

  // Destroy existing chart if it exists
  if (window.myPieChart) {
    window.myPieChart.destroy();
  }

  window.myPieChart = new Chart(ctx, {
    type: 'pie',
    data: {
      labels: labels,
      datasets: [{
        label: 'Expenses Per Category',
        data: data,
        borderWidth: 1
      }]
    },
    options: {
      plugins: {
        title: {
          display: true,
          text: 'Expenses Per Category'
        }
      }
    }
  });
};

const getChartData = () => {
  console.log("fetching");
  fetch("/expense_category_summary")
    .then(res => res.json())
    .then(results => {
      console.log("result", results);

      const category_data = results.expense_category_data;

      if (!category_data) {
        console.error("Expense category data is not available");
        return;
      }

      const [labels, data] = [Object.keys(category_data), Object.values(category_data)];

      renderChart(data, labels);
    })
    .catch(error => {
      console.error("Error fetching data:", error);
    });
};

document.addEventListener('DOMContentLoaded', getChartData);