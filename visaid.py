# PARAMETERS

vis = ''   #filename, ensure resolution is multiple of 4 i.e 4096x4096


# IMPORTS

from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from astropy.nddata import Cutout2D

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

import numpy as np



# ANIMATION UPDATE FUNCTION

def update(chan, data, centre, size, wcs, plot, title):

    image = data[0,chan,:,:]

    cutout = Cutout2D(image, centre, size, wcs=wcs)

    plot.set_array(cutout.data)
    title.set_text(f'Channel {chan}')

    if chan % 20 == 0: print(chan, end='', flush=True)  # crude progress bar
    elif chan % 4 == 0: print('.', end='', flush=True)

    return plot, title



# EXTRACT DATA, CREATE NECESSITIES

with fits.open(vis) as file:

    data = file[0].data
    hdr = file[0].header

wcs = WCS(hdr).celestial
ny,nx = data[0,0,:,:].shape

print('Data extracted\n', flush=True)



# REGION ANIMATION

for i in range(1,5):
  for j in range(1,5):

    print(f'Region {i},{j}:', flush=True)
    
    # initialise
    centre = ((2*i-1)*nx/8, (2*j-1)*ny/8)
    size = (nx/4, ny/4)
    
    cutout = Cutout2D(data[0,0,:,:], position=centre, size=size, wcs=wcs)
    
    f = plt.figure()
    a = f.add_subplot(111, projection=cutout.wcs)
    
    a.set_xlabel('RA')
    a.set_ylabel('Dec')
    
    vn,vx = np.nanpercentile(cutout.data, [.1,99.9])
    plot = a.imshow(cutout.data, cmap='inferno', vmin=vn, vmax=vx, animated=True)
    title = a.set_title('Channel 0')
    f.colorbar(plot, ax=a)
    
    # animate
    nchan = data.shape[1]
    ani = FuncAnimation(f, update, frames=nchan, interval=200, blit=True, fargs=(data, centre, size, wcs, plot, title))
    ani.save(f'animation{i}{j}.mp4')
    
    plt.close(f)
    print(f'\nWritten to animation{i}{j}.mp4\n', flush=True)
