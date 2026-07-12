const searchField = document.querySelector("#searchField");
const tableOutput= document.querySelector(".table-output");
const appTable= document.querySelector(".app-table");
const paginationContainer = document.querySelector(".pagination-container");
const tbody = document.querySelector(".table-body")

tableOutput.style.display="none";
// Function to get the CSRF token from the cookie
function getCSRFToken() {
    const csrfToken = document.cookie.split(';').find(cookie => cookie.trim().startsWith('csrftoken='));
    return csrfToken ? csrfToken.split('=')[1] : '';
}

searchField.addEventListener("keyup", (e) => {
    const searchValue = e.target.value;

    if(searchValue.length > 0) {
        paginationContainer.style.display = "none";
        tbody.innerHTML = "";
        console.log('object',searchValue);
        const csrfToken = getCSRFToken();

        // API call to filter data based on search criteria
        // Display filtered data in the table

        fetch("/userincome/search_income/", {
            body: JSON.stringify({ searchText: searchValue }),
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": csrfToken,  // Include CSRF token in the request header
            }
            }).then((res) => res.json())
            .then((data) => {
                console.log("data", data);

             // Display the table with filtered data
                appTable.style.display="none";
                tableOutput.style.display="block";
             
                if(data.length === 0){
                    tableOutput.innerHTML= "No results found";
             }else{
                    data.forEach((item) =>{
                        tbody.innerHTML += `
                        <tr>
                        <td>${item.amount}</td>
                        <td>${item.source}</td>
                        <td>${item.description}</td>
                        <td>${item.date}</td>
                        </tr>`;  
                    });
                    
             }
          });
    }
    else{
        tableOutput.style.display="none";
        appTable.style.display="block";
        paginationContainer.style.display="block";
    }
});