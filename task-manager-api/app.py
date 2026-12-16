from factory import create_app

app = create_app()

if __name__ == '__main__':
    settings = app.config['SETTINGS']
    app.run(debug=settings.debug, host=settings.host, port=settings.port)
