document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const analyzeBtn = document.getElementById('analyze-btn');
    const statusText = document.getElementById('status-text');
    const resultSection = document.getElementById('result-section');
    const resultContent = document.getElementById('result-content');

    // Drag & Drop Interactions
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('border-brand-500', 'bg-brand-50');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('border-brand-500', 'bg-brand-50');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('border-brand-500', 'bg-brand-50');
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            updateStatus(`Selected: ${e.dataTransfer.files.length} file(s)`);
        }
    });

    // Make the entire drop zone clickable to trigger file input
    dropZone.addEventListener('click', (e) => {
        // Prevent recursive triggering if the click is on the button itself (optional, but good practice)
        if (e.target !== analyzeBtn) {
            fileInput.click();
        }
    });

    // Handle file selection via Click
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            updateStatus(`Selected: ${fileInput.files.length} file(s)`);
        }
    });

    // Prevent button click from triggering file input if nested, though here it's fine
    analyzeBtn.addEventListener('click', async (e) => {
        e.stopPropagation(); // Stop bubbling to dropZone

        if (!fileInput.files.length) {
            alert('Please select at least one file.');
            return;
        }

        const formData = new FormData();
        // Append all selected files using the key 'files' (matching backend)
        for (let i = 0; i < fileInput.files.length; i++) {
            formData.append('files', fileInput.files[i]);
        }

        // UI Loading State
        analyzeBtn.disabled = true;
        analyzeBtn.innerHTML = '<svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white inline" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg> Analyzing...';

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                renderResults(data);
                resultSection.classList.remove('hidden');
                // Scroll to results
                resultSection.scrollIntoView({ behavior: 'smooth' });
            } else {
                alert('Error: ' + (data.error || 'Upload failed'));
            }
        } catch (error) {
            alert('Network error: ' + error.message);
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyze Documents';
        }
    });

    function updateStatus(msg) {
        statusText.textContent = msg;
    }

    function renderResults(data) {
        const { extracted, analysis, suggestions } = data;
        const newTax = analysis.new_regime.total_tax;
        const oldTax = analysis.old_regime.total_tax;

        // Format currency helper
        const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

        // Helper to generate Breakdown Rows
        const renderRows = (breakdown) => {
            if (!breakdown || !Array.isArray(breakdown)) return '<tr><td colspan="3" class="px-6 py-4 text-center text-slate-500">No tax applicable</td></tr>';
            return breakdown.map(item => `
            <tr class="bg-white border-b hover:bg-slate-50">
                <td class="px-6 py-4 font-medium text-slate-900">${item.slab}</td>
                <td class="px-6 py-4">${item.rate}</td>
                <td class="px-6 py-4 text-right">${fmt(item.tax)}</td>
            </tr>
            `).join('');
        };

        // Render Suggestions Helper
        const renderSuggestions = () => {
            if (!suggestions || suggestions.length === 0) return '';
            return suggestions.map(s => `
                <div class="bg-amber-50 border border-amber-200 rounded-lg p-4 flex items-start gap-3 w-full">
                    <div class="mt-1 bg-amber-100 p-2 rounded text-amber-600 shrink-0">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
                    </div>
                    <div>
                        <h4 class="font-bold text-amber-900">${s.title}</h4>
                        <p class="text-sm text-amber-800 mt-1">${s.text}</p>
                        ${s.potential_save > 0 ? `<div class="mt-2 inline-block bg-white/50 px-2 py-1 rounded text-xs font-semibold text-amber-700">Potential Tax Save: ${fmt(s.potential_save)}</div>` : ''}
                    </div>
                </div>
             `).join('');
        }

        resultContent.innerHTML = `
            <div class="space-y-12">
                
                <!-- 1. Summary Card -->
                <div class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                    <div class="bg-slate-900 px-6 py-4 flex justify-between items-center">
                        <h3 class="font-bold text-white text-lg">📄 Summary from ${data.files_processed ? data.files_processed.length : 1} Document(s)</h3>
                    </div>
                    <div class="p-6">
                        <table class="w-full text-sm text-left text-slate-600">
                            <thead class="text-xs text-slate-700 uppercase bg-slate-50 border-b">
                                <tr>
                                    <th class="px-4 py-3">Particulars</th>
                                    <th class="px-4 py-3 text-right">Amount (₹)</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-100">
                                <tr><td class="px-4 py-3 font-medium">Gross Salary</td><td class="px-4 py-3 text-right text-slate-900 font-bold">${fmt(extracted.gross_salary)}</td></tr>
                                <tr><td class="px-4 py-3">Standard Deduction (Old)</td><td class="px-4 py-3 text-right">50,000</td></tr>
                                <tr><td class="px-4 py-3">Professional Tax</td><td class="px-4 py-3 text-right">${fmt(extracted.professional_tax || 0)}</td></tr>
                                <tr><td class="px-4 py-3 bg-slate-50 font-bold">Gross Total Income</td><td class="px-4 py-3 text-right bg-slate-50 font-bold text-slate-900">${fmt(extracted.gross_salary - 50000 - (extracted.professional_tax || 0))}</td></tr>
                                <tr><td class="px-4 py-3">80C</td><td class="px-4 py-3 text-right">${fmt(extracted.deductions_80c || 0)}</td></tr>
                                <tr><td class="px-4 py-3">80D</td><td class="px-4 py-3 text-right">${fmt(extracted.deductions_80d || 0)}</td></tr>
                                <tr><td class="px-4 py-3 text-indigo-600 font-bold">Total Deductions</td><td class="px-4 py-3 text-right text-indigo-600 font-bold">${fmt(analysis.old_regime.total_deductions)}</td></tr>
                                <tr class="bg-indigo-50"><td class="px-4 py-3 font-bold text-indigo-900">Taxable Income (Old Regime)</td><td class="px-4 py-3 text-right font-bold text-indigo-900">${fmt(analysis.old_regime.taxable_income)}</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- Suggestions Section -->
                <div class="bg-gradient-to-r from-amber-50 to-orange-50 rounded-xl p-6 border border-amber-100 shadow-sm">
                    <h3 class="font-bold text-amber-900 text-lg mb-4 flex items-center gap-2">
                        💡 AI Tax Saving Suggestions
                    </h3>
                    <div class="grid md:grid-cols-2 gap-4">
                        ${renderSuggestions() || '<p class="text-amber-800 text-sm">No specific suggestions found based on the provided data. You are doing great! 🎉</p>'}
                    </div>
                </div>

                <div class="grid md:grid-cols-2 gap-8">
                    <!-- 2. Old Regime Calculation -->
                    <div class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden flex flex-col">
                        <div class="bg-slate-100 px-6 py-4 border-b border-slate-200">
                            <h3 class="font-bold text-slate-800">🧮 1️⃣ OLD TAX REGIME</h3>
                        </div>
                        <div class="p-6 flex-grow">
                            <div class="mb-4">
                                <span class="text-sm text-slate-500">Taxable Income</span>
                                <div class="text-2xl font-bold text-slate-900">${fmt(analysis.old_regime.taxable_income)}</div>
                            </div>
                            
                            <table class="w-full text-sm text-left mb-6">
                                <thead class="text-xs uppercase bg-slate-50"><tr><th class="p-2">Slab</th><th class="p-2">Rate</th><th class="p-2 text-right">Tax</th></tr></thead>
                                <tbody class="divide-y divide-slate-100">
                                    ${renderRows(analysis.old_regime.tax_breakdown)}
                                </tbody>
                            </table>
                            
                            <div class="border-t pt-4 space-y-2">
                                <div class="flex justify-between text-sm"><span>Tax</span><span>${fmt(analysis.old_regime.total_tax - analysis.old_regime.cess)}</span></div>
                                <div class="flex justify-between text-sm"><span>Cess (4%)</span><span>${fmt(analysis.old_regime.cess)}</span></div>
                                <div class="flex justify-between font-bold text-lg text-slate-900 mt-2 pt-2 border-t">
                                    <span>Total Payable</span>
                                    <span>${fmt(analysis.old_regime.total_tax)}</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 3. New Regime Calculation -->
                    <div class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden flex flex-col relative">
                        <div class="bg-emerald-50 px-6 py-4 border-b border-emerald-100">
                            <h3 class="font-bold text-emerald-800">🧮 2️⃣ NEW TAX REGIME (FY25-26)</h3>
                            <span class="absolute top-4 right-4 bg-emerald-100 text-emerald-800 text-xs px-2 py-1 rounded-full font-medium">Budget 2025</span>
                        </div>
                        <div class="p-6 flex-grow">
                             <div class="mb-6 bg-slate-50 p-4 rounded-lg text-sm">
                                <div class="font-semibold mb-2">⚠️ Key Differences</div>
                                <ul class="space-y-1 text-slate-600">
                                    <li class="flex items-center gap-2"><svg class="w-4 h-4 text-green-500" fill="currentColor" viewBox="0 0 20 20"><path d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"/></svg> Std Deduction ₹75,000 Allowed</li>
                                    <li class="flex items-center gap-2"><svg class="w-4 h-4 text-red-500" fill="currentColor" viewBox="0 0 20 20"><path d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"/></svg> 80C/80D NOT Allowed</li>
                                </ul>
                            </div>

                            <div class="mb-4">
                                <span class="text-sm text-slate-500">Taxable Income</span>
                                <div class="text-2xl font-bold text-slate-900">${fmt(analysis.new_regime.taxable_income)}</div>
                            </div>
                            
                            <table class="w-full text-sm text-left mb-6">
                                <thead class="text-xs uppercase bg-slate-50"><tr><th class="p-2">Slab</th><th class="p-2">Rate</th><th class="p-2 text-right">Tax</th></tr></thead>
                                <tbody class="divide-y divide-slate-100">
                                    ${renderRows(analysis.new_regime.tax_breakdown)}
                                </tbody>
                            </table>
                            
                            <div class="border-t pt-4 space-y-2">
                                <div class="flex justify-between text-sm"><span>Tax</span><span>${fmt(analysis.new_regime.total_tax - analysis.new_regime.cess)}</span></div>
                                <div class="flex justify-between text-sm"><span>Cess (4%)</span><span>${fmt(analysis.new_regime.cess)}</span></div>
                                <div class="flex justify-between font-bold text-lg text-slate-900 mt-2 pt-2 border-t">
                                    <span>Total Payable</span>
                                    <span>${fmt(analysis.new_regime.total_tax)}</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 4. Final Comparison -->
                <div class="bg-gradient-to-r from-slate-900 to-slate-800 rounded-xl p-8 text-center text-white shadow-2xl">
                    <h3 class="text-2xl font-bold mb-8">🏆 Final Comparison</h3>
                    <div class="grid grid-cols-2 gap-8 max-w-2xl mx-auto mb-8">
                        <div class="bg-white/10 rounded-xl p-6 backdrop-blur-sm">
                            <div class="text-slate-400 text-sm uppercase tracking-wider mb-2">Old Regime</div>
                            <div class="text-2xl font-bold">${fmt(oldTax)}</div>
                        </div>
                        <div class="bg-white/10 rounded-xl p-6 backdrop-blur-sm border-2 border-emerald-500 relative">
                             <div class="absolute -top-3 left-1/2 -translate-x-1/2 bg-emerald-500 text-white text-xs px-3 py-1 rounded-full font-bold">New Regime</div>
                            <div class="text-slate-400 text-sm uppercase tracking-wider mb-2">New Regime</div>
                            <div class="text-2xl font-bold">${fmt(newTax)}</div>
                        </div>
                    </div>
                    
                    <div class="inline-block bg-emerald-500/20 border border-emerald-500/50 rounded-lg px-8 py-4">
                        <div class="text-emerald-400 font-bold text-xl flex items-center justify-center gap-2">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
                            Recommendation: ${analysis.recommendation}
                        </div>
                        <p class="text-emerald-200 mt-2">💡 You save approx <span class="font-bold text-white">${fmt(analysis.savings)}</span></p>
                    </div>
                </div>

            </div>
        `;
    }
});
