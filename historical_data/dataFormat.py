import xarray as xr
                                                                                                                                    
# Open the file                                                                                                                     
ds = xr.open_dataset('your_file.nc')                                                                                                
                                                                                                                                    
# View the dataset structure                                                                                                        
print(ds)