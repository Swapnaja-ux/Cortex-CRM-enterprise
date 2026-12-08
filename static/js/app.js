// ==============================
// Sidebar Toggle Functionality
// ==============================

document.getElementById('menu')?.addEventListener('click', () => {

    document.getElementById('sidebar').classList.toggle('open');

});


// ==============================
// Retrieve Chart Data
// ==============================

const data = document.getElementById('chart-data');


// Check if Chart Data and Chart.js Exist

if (data && window.Chart) {

    // Convert JSON Data into JavaScript Objects

    JSON.parse(data.textContent).forEach((c, i) => {

        // Create a New Chart

        new Chart(document.getElementById('chart' + i), {

            // Chart Type

            type: c.type,


            // Chart Data

            data: {

                labels: c.labels,

                datasets: [

                    {

                        // Chart Title

                        label: c.title,


                        // Chart Values

                        data: c.values,


                        // Chart Background Colours

                        backgroundColor: [

                            '#6366f1',
                            '#14b8a6',
                            '#f59e0b',
                            '#ec4899',
                            '#94a3b8',
                            '#3b82f6',
                            '#a855f7'

                        ],


                        // Chart Border Colour

                        borderColor: '#6366f1',


                        // Rounded Chart Corners

                        borderRadius: 5,


                        // Smooth Line Chart Curves

                        tension: 0.35

                    }

                ]

            },


            // Chart Configuration

            options: {

                // Responsive Chart

                responsive: true,


                // Allow Custom Chart Height

                maintainAspectRatio: false,


                // Chart Plugins

                plugins: {

                    // Chart Legend

                    legend: {

                        display: c.type === 'doughnut'

                    }

                }

            }

        });

    });

}