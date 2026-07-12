const renderChart = (data, labels) => {
    const ctx = document.getElementById('myChartDoughnut').getContext('2d');
  
    new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: labels,
        datasets: [{
          label: 'Last 6 months expenses',
          data: data,  // Use 'data' instead of 'results'
          borderWidth: 1
        }]
      },
      options: {
        scales: {
          y: {
            beginAtZero: true
          }
        },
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
  
        // Ensure the data exists before proceeding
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
  
  // document.onload=getChartData();
  
  