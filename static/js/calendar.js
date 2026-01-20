document.addEventListener('DOMContentLoaded', function() {
    var calendarEl = document.getElementById('calendar');
    var eventModal = document.getElementById('eventModal');
    var bookingModal = document.getElementById('bookingModal');
    var closeBtn = document.getElementsByClassName('close')[0];
    var closeBookingBtn = document.getElementsByClassName('close-booking')[0];
    
    // Initialize FullCalendar
    var calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        buttonText: {
            today: 'Hari Ini',
            month: 'Bulan',
            week: 'Minggu',
            day: 'Hari'
        },
        locale: 'id',
        firstDay: 1,
        slotMinTime: '07:00:00',
        slotMaxTime: '20:00:00',
        allDaySlot: false,
        height: 'auto',
        
        // Load events from API
        events: function(info, successCallback, failureCallback) {
            fetch(`/api/bookings?start=${info.startStr.split('T')[0]}&end=${info.endStr.split('T')[0]}`)
                .then(response => response.json())
                .then(data => successCallback(data))
                .catch(error => {
                    console.error('Error loading events:', error);
                    failureCallback(error);
                });
        },
        
        // Click event to show details
        eventClick: function(info) {
            var event = info.event;
            var props = event.extendedProps;
            
            var detailsHTML = `
                <div class="event-detail">
                    <p><strong>Lab:</strong> ${props.lab_name}</p>
                    <p><strong>Peminjam:</strong> ${props.nama_peminjam}</p>
                    <p><strong>Tanggal:</strong> ${event.start.toLocaleDateString('id-ID')}</p>
                    <p><strong>Waktu:</strong> ${event.start.toLocaleTimeString('id-ID', {hour: '2-digit', minute: '2-digit'})} - ${event.end.toLocaleTimeString('id-ID', {hour: '2-digit', minute: '2-digit'})}</p>
                    <p><strong>Keperluan:</strong> ${props.keperluan}</p>
                    <p><strong>Status:</strong> <span class="status-badge status-${props.status}">${props.status}</span></p>
                </div>
            `;
            
            document.getElementById('eventDetails').innerHTML = detailsHTML;
            eventModal.style.display = 'block';
        }
    });
    
    calendar.render();
    
    // Modal handlers
    closeBtn.onclick = function() {
        eventModal.style.display = 'none';
    }
    
    closeBookingBtn.onclick = function() {
        bookingModal.style.display = 'none';
    }
    
    window.onclick = function(event) {
        if (event.target == eventModal) {
            eventModal.style.display = 'none';
        }
        if (event.target == bookingModal) {
            bookingModal.style.display = 'none';
        }
    }
    
    // Open booking modal
    document.getElementById('btnBooking').onclick = function() {
        // Set default date to today
        var today = new Date().toISOString().split('T')[0];
        document.querySelector('input[name="tanggal"]').value = today;
        bookingModal.style.display = 'block';
    }
    
    // Submit booking form
    document.getElementById('bookingForm').onsubmit = function(e) {
        e.preventDefault();
        
        var formData = new FormData(this);
        var data = {
            lab_name: formData.get('lab_name'),
            tanggal: formData.get('tanggal'),
            jam_mulai: formData.get('jam_mulai'),
            jam_selesai: formData.get('jam_selesai'),
            keperluan: formData.get('keperluan')
        };
        
        fetch('/api/bookings/create', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                alert(result.message);
                bookingModal.style.display = 'none';
                calendar.refetchEvents(); // Reload events
                document.getElementById('bookingForm').reset();
            } else {
                alert('Error: ' + result.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Terjadi kesalahan saat membuat booking');
        });
    }
});

function closeBookingModal() {
    document.getElementById('bookingModal').style.display = 'none';
}