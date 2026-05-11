def create_templates():
    if not os.path.exists('templates'):
        os.makedirs('templates')

    background_url = "https://images.unsplash.com/photo-1617049130143-65f720096fcd?ixlib=rb-4.0.3&auto=format&fit=crop&w=1350&q=80"

    html_style = f"""
        body {{
            padding: 40px;
            background-image: url('{background_url}');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            font-family: Arial, sans-serif;
        }}
        .container {{
            background-color: rgba(255, 255, 255, 0.9);
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.2);
            max-width: 600px;
            margin: auto;
        }}
    """

    # index.html
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(f'''<!DOCTYPE html>
<html>
<head>
    <title>Online Fraud Detection</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>{html_style}</style>
</head>
<body>
    <div class="container">
        <h1 class="text-center">Online Payment Fraud Detection</h1>
        <form action="/predict" method="post">
            <div class="mb-3">
                <label for="type" class="form-label">Transaction Type:</label>
                <select class="form-select" id="type" name="type" required>
                    <option value="" disabled selected>Select type</option>
                    <option value="1">CASH OUT</option>
                    <option value="2">PAYMENT</option>
                    <option value="3">CASH IN</option>
                    <option value="4">TRANSFER</option>
                    <option value="5">DEBIT</option>
                </select>
            </div>
            <div class="mb-3">
                <label for="amount" class="form-label">Amount:</label>
                <input type="number" class="form-control" name="amount" step="0.01" required>
            </div>
            <div class="mb-3">
                <label for="oldbalance" class="form-label">Old Balance:</label>
                <input type="number" class="form-control" name="oldbalance" step="0.01" required>
            </div>
            <div class="mb-3">
                <label for="newbalance" class="form-label">New Balance:</label>
                <input type="number" class="form-control" name="newbalance" step="0.01" required>
            </div>
            <button type="submit" class="btn btn-primary w-100">Detect Fraud</button>
        </form>
    </div>
</body>
</html>''')

    # Template bodies for result and error pages (escaped Jinja syntax)
    for template_name, message in [('result.html', 'Fraud Detection Result'), ('error.html', 'Error')]:
        body = '''
            <h1 class="text-center">{}</h1>
            {{% if prediction %}}
            <h2 class="{{{{ 'text-danger' if prediction == 'Fraud' else 'text-success' }}}} text-center">{{{{ prediction }}}}</h2>
            <div class="mt-4">
                <p><strong>Transaction Type:</strong> {{{{ transaction_type }}}}</p>
                <p><strong>Amount:</strong> Rs.{{{{ amount }}}}</p>
                <p><strong>Old Balance:</strong> Rs.{{{{ old_balance }}}}</p>
                <p><strong>New Balance:</strong> Rs.{{{{ new_balance }}}}</p>
            </div>
            {{% else %}}
            <div class="alert alert-danger mt-4">{{{{ error }}}}</div>
            {{% endif %}}
            <div class="text-center mt-4">
                <a href="/" class="btn btn-secondary">Go Back</a>
            </div>
        '''.format(message)

        with open(f'templates/{template_name}', 'w', encoding='utf-8') as f:
            f.write(f'''<!DOCTYPE html>
<html>
<head>
    <title>{message}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>{html_style}</style>
</head>
<body>
    <div class="container">
        {body}
    </div>
</body>
</html>''')
