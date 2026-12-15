#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
int main(){@autoreleasepool {
id<MTLDevice> d=MTLCreateSystemDefaultDevice();
NSLog(@"%@",d.name);
if(!d)return 1;
NSError* e; auto lib=[d newLibraryWithSource:@"#include <metal_stdlib>\nusing namespace metal; kernel void testK(uint2 i [[thread_position_in_grid]]){}" options:nil error:&e];NSLog(@"%@ %@",lib,e);
return 0;}}
