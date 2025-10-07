from pyngrok import ngrok
import os
import subprocess
import time

def start_ngrok():
    # Start Flask server in the background
    flask_process = subprocess.Popen(
        ['python', '-m', 'flask', 'run', '--port=5001'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        # Set up ngrok tunnel
        public_url = ngrok.connect(5001, bind_tls=True).public_url
        print(f'\n\n🔥 Public URL: {public_url}/student/dashboard\n')
        print('Press Ctrl+C to stop the server and close the tunnel\n')
        
        # Keep the script running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print('\nShutting down server...')
        flask_process.terminate()
        ngrok.kill()
        print('Server and tunnel closed. Goodbye!')

if __name__ == '__main__':
    # Set Flask environment variables
    os.environ['FLASK_APP'] = 'run.py'
    os.environ['FLASK_ENV'] = 'development'
    
    print('Starting server and creating secure tunnel...')
    start_ngrok()
