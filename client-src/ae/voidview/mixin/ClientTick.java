package ae.voidview.mixin;
import ae.voidview.VoidState;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=class_310.class,remap=false)
public class ClientTick {
 @Inject(method="method_1574()V",at=@At("TAIL"),remap=false)
 private void ae$updateBounds(CallbackInfo ci){VoidState.tick((class_310)(Object)this);}
}
