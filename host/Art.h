#import <UIKit/UIKit.h>
#import "mac/ui_abi.h"

/// Paints the wallpapers and 3D icons and uploads them. Image numbers (also used in view.blood):
/// 1 dark wallpaper, 2 light wallpaper, 10 + n the icon on line n of `icons`.
void OrchardUploadArt(UiMetal *metal, NSString *icons, CGSize points);
