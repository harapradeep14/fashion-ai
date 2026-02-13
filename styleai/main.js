(function () {
    const $ = (s) => document.querySelector(s);
    const $$ = (s) => document.querySelectorAll(s);

    const dropZone = $('#dropZone');
    const fileInput = $('#fileInput');
    const previewImage = $('#previewImage');
    const analyzeBtn = $('#analyzeBtn');
    const loadingOverlay = $('#loadingOverlay');
    const errorMessage = $('#errorMessage');

    let uploadedFile = null;
    let selectedGender = 'Female';
    let selectedTone = 'Fair';
    let selectedModel = 'llama-3.2-90b-vision-preview';

    // Gender toggle
    $('#genderFemale').onclick = () => {
        selectedGender = 'Female';
        $('#genderFemale').classList.add('active');
        $('#genderMale').classList.remove('active');
    };
    $('#genderMale').onclick = () => {
        selectedGender = 'Male';
        $('#genderMale').classList.add('active');
        $('#genderFemale').classList.remove('active');
    };

    // Tone selection
    $$('.swatch').forEach(btn => {
        btn.onclick = () => {
            $$('.swatch').forEach(s => s.classList.remove('active'));
            btn.classList.add('active');
            selectedTone = btn.dataset.tone;
        };
    });

    // Model selection
    $('#modelSelect').onchange = (e) => {
        selectedModel = e.target.value;
    };

    // Upload handling
    dropZone.onclick = () => fileInput.click();
    fileInput.onchange = (e) => {
        const file = e.target.files[0];
        if (file) {
            uploadedFile = file;
            const reader = new FileReader();
            reader.onload = (ev) => {
                previewImage.src = ev.target.result;
                $('#dropZoneContent').classList.add('hidden');
                $('#dropZonePreview').classList.remove('hidden');
                analyzeBtn.disabled = false;
            };
            reader.readAsDataURL(file);
        }
    };

    $('#removeImageBtn').onclick = (e) => {
        e.stopPropagation();
        uploadedFile = null;
        fileInput.value = '';
        $('#dropZoneContent').classList.remove('hidden');
        $('#dropZonePreview').classList.add('hidden');
        analyzeBtn.disabled = true;
    };

    function showError(msg) {
        errorMessage.innerHTML = `<div class="error-message">❌ ${msg}</div>`;
    }

    function clearError() {
        errorMessage.innerHTML = '';
    }

    analyzeBtn.onclick = async () => {
        clearError();
        if (!uploadedFile) {
            showError('Please upload a photo first!');
            return;
        }

        loadingOverlay.classList.remove('hidden');
        spawnParticles();

        let progress = 0;
        const progFill = $('#loadingProgressFill');
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) clearInterval(interval);
            progFill.style.width = Math.min(progress, 90) + '%';
        }, 300);

        try {
            // Local analysis logic (replacing backend fetch)
            console.log('Analyzing locally:', { gender: selectedGender, tone: selectedTone, model: selectedModel });

            const palettes = {
                'Fair': [{ color: '#5D3FD3' }, { color: '#E6E6FA' }, { color: '#FFB6C1' }, { color: '#008080' }],
                'Medium': [{ color: '#800020' }, { color: '#DAA520' }, { color: '#2E8B57' }, { color: '#F4C2C2' }],
                'Olive': [{ color: '#FF7F50' }, { color: '#4B0082' }, { color: '#708238' }, { color: '#E0B0FF' }],
                'Deep': [{ color: '#FFD700' }, { color: '#FFFFFF' }, { color: '#00BFFF' }, { color: '#B22222' }]
            };

            const recommendations = {
                'Female': `Based on your ${selectedTone} skin tone and style, we recommend: \n1. Pastel flowy dresses for a soft look.\n2. Gold accessories to complement your undertones.\n3. Experimenting with jewel tones like Emerald or Sapphire for evening wear.`,
                'Male': `Based on your ${selectedTone} skin tone and style, we recommend: \n1. Neutral linen shirts for a sophisticated summer look.\n2. Dark denim paired with earthy-toned jackets.\n3. Silver or Titanium watches as a refined accessory.`
            };

            // Simulate network delay
            await new Promise(resolve => setTimeout(resolve, 2000));

            const result = {
                'skin_info': `Detected ${selectedTone} skin tone with neutral undertones. ${selectedModel} suggests a vibrant yet balanced approach.`,
                'colorPalette': palettes[selectedTone] || palettes['Fair'],
                'recommendations': recommendations[selectedGender] || "Stylish and modern pieces tailored to your profile."
            };

            progFill.style.width = '100%';
            setTimeout(() => {
                loadingOverlay.classList.add('hidden');
                $('#uploadSection').classList.add('hidden');
                $('#recommendations').classList.remove('hidden');
                renderData(result);
            }, 500);

        } catch (err) {
            loadingOverlay.classList.add('hidden');
            clearInterval(interval);
            console.error('Error:', err);
            showError(err.message || 'Failed to analyze.');
        }
    };

    function renderData(data) {
        if (data.skin_info) {
            $('#skinInfo').textContent = data.skin_info;
        }

        if (data.colorPalette && Array.isArray(data.colorPalette)) {
            $('#paletteRow').innerHTML = data.colorPalette.map(c => `<div class="palette-chip" style="background:${c.color}"></div>`).join('');
        }

        if (data.recommendations) {
            $('#recoText').textContent = data.recommendations;
        }
    }

    $('#resetBtn').onclick = () => {
        clearError();
        $('#recommendations').classList.add('hidden');
        $('#uploadSection').classList.remove('hidden');
    };

    function fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = reject;
            reader.readAsDataURL(file);
        });
    }

    function spawnParticles() {
        const canvas = $('#particleCanvas');
        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        const particles = [];
        for (let i = 0; i < 50; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                s: Math.random() * 5 + 1,
                vx: (Math.random() - 0.5) * 2,
                vy: (Math.random() - 0.5) * 2,
                c: ['#C9A84C', '#E6E6FA', '#FFDAB9'][Math.floor(Math.random() * 3)]
            });
        }
        function anim() {
            if (loadingOverlay.classList.contains('hidden')) return;
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            particles.forEach(p => {
                p.x += p.vx; p.y += p.vy;
                if (p.x < 0) p.x = canvas.width;
                if (p.x > canvas.width) p.x = 0;
                if (p.y < 0) p.y = canvas.height;
                if (p.y > canvas.height) p.y = 0;
                ctx.fillStyle = p.c;
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.s, 0, Math.PI * 2);
                ctx.fill();
            });
            requestAnimationFrame(anim);
        }
        anim();
    }
})();
