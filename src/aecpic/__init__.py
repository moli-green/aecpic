'''
It download an image useing HTTP or HTTPS protocol, Download the image file from URL, and set it as background of Anvil Editor window.
'''

import sys
import os
import tempfile
import json
import click
import requests
from PIL import Image
import pillow_avif
from magika import Magika

def getSuffix(byts):
    '''
    get the filetype in the byts, and change sufifix
    
    '''
    m = Magika()
    mr = m.identify_bytes(byts)
    filetype = str(mr.output.label)

    match filetype:
        case 'png':
            return '.png'
        case 'jpeg':
            return '.jpeg'
        case 'webp':
            return '.webp'
        case 'mp4':
            return '.avif'
        case 'gif':
            return '.gif'
        case _:
            raise RuntimeError(f'this image type not supported. {filetype}')

def download(url):
    '''
    download the iamge file to the temporary file.

    >>> import aecpic
    >>> r = aecpic.download('https://moli-green.xyz/img.webp')
    >>> assert r != ''
    '''

    r = requests.get(url)
    suffix = getSuffix(r.content)

    #cr = subprocess.run(['curl', url], capture_output = True)
    #if cr.returncode != 0:
    #    raise RuntimeError('Downlad failed.')
    #
    #suffix = getSuffix(cr.stdout)

    filename = None
    with tempfile.NamedTemporaryFile(
            mode='wb',
            delete=False,
            suffix=suffix) as f:
        f.write(r.content)
        filename = f.name
    return filename

def getPNG(url):
    '''
    Download the file from the URL, convert and save to PNG format.

    >>> import aecpic
    >>> r = aecpic.getPNG('https://moli-green.xyz/img.webp')
    >>> assert r != ''
    '''

    png_filename = ''
    with tempfile.NamedTemporaryFile(
            mode='wb',
            delete=False,
            suffix='.png') as f:
        png_filename = f.name
    filename = download(url)
#    print(filename)
    img = Image.open(filename)
    img.save(png_filename)
    return png_filename

def get_anvil_window(host='localhost'):
    '''
    Get or create Anvil's window.
    '''

    ANVIL_API_PORT = os.environ['ANVIL_API_PORT']
    ANVIL_API_SESS = os.environ['ANVIL_API_SESS']
    ANVIL_WIN_ID = os.environ['ANVIL_WIN_ID']

    if ANVIL_WIN_ID != '':
        return ANVIL_WIN_ID
    
    h = {
        'Anvil-Sess': ANVIL_API_SESS,
        'Accept': 'application/json',
	}

    s = f'http://{host}:{int(ANVIL_API_PORT)}/wins'

    r = requests.post(s, headers=h)

    if r.status_code != requests.codes.ok:
        raise RuntimeError(f'status code: {r.status_code}')
    
    ANVIL_WIN_ID = r.json()['Id']

    return ANVIL_WIN_ID

def anvil_Pic(host='localhost', url=None):
    '''
    Pic command send to Anvil.
    '''
    if not url:
        raise RuntimeError('not have url.')

    filename = getPNG(url)

    ANVIL_API_PORT = os.environ['ANVIL_API_PORT']
    ANVIL_API_SESS = os.environ['ANVIL_API_SESS']
    ANVIL_WIN_ID = get_anvil_window()

    h = {
        'Anvil-Sess': ANVIL_API_SESS,
        'Accept': 'application/json',
	}
   
    d = {
        'Winid': int(ANVIL_WIN_ID),
        'Cmd': 'Pic',
        'Args': [filename, 'fit'],
    }

    s = f'http://{host}:{int(ANVIL_API_PORT)}/execute'

    r = requests.post(s, headers=h, data=json.dumps(d))
	
    if r.status_code != requests.codes.ok:
        raise RuntimeError(f'status code: {r.status_code}')

@click.command()
@click.option('--host', default='localhost', help='host name')
@click.argument('url')
def cli(host, url):
    '''Open the Image for URL in Anvil.'''

    if 'ANVIL_API_PORT' not in os.environ:
        print('not in Anvil.')
        sys.exit(1)

    anvil_Pic(host, url)

