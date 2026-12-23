#include "Chalmette.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

namespace {
struct Column {
    double X,Y,Travel,Flank,Start,End;
    int Files,Ranks;
};
// Game metres. The east-bank columns break away. The west-bank force advances later.
constexpr Column Columns[]={
    {158,-145,140,-12,5,58,19,5}, {187,-111,147,-15,5,58,15,4},
    {142,-34,121,21,3,51,14,4}, {201,-45,128,-50,22,69,16,4},
    {159,151,210,9,33,105,17,4}, {-15,143,85,-6,78,112,21,2}
};
constexpr int Guns[]={-9,-24,-39,-47,-76,-106,-136,-164,105,126,152,173};
double Ease(double t) {
    t=FMath::Clamp(t,0.,1.);
    return t*t*(3.-2.*t);
}
}
AChalmette::AChalmette() {
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Battle")));
}
double AChalmette::Terrain(FVector P) {
    const double X=P.X*.01,Y=P.Y*.01;
    double Land=FMath::Clamp(FMath::Max(-Y,Y-94)*.47,-2.,1.35);
    if(Land<1.35) return Land*100;
    Land+=.044*sin(X*.7+Y*.25)+.03*cos(Y*1.51-X*.38);
    if(Y>-196 && Y<-3) {
        Land+=1.79*FMath::Clamp(FMath::Min((X+5)/4,(4-X)/3),0.,1.);
        Land-=1.89*FMath::Clamp(FMath::Min((X-3.5)/1.8,(9.5-X)/1.8),0.,1.);
    }
    if(Y>98 && Y<182) Land+=1.07*FMath::Clamp(FMath::Min((X+18)/3,(-10-X)/3),0.,1.);
    return 100*Land;
}
bool AChalmette::Obstacle(FVector P) {
    const double X=P.X*.01,Y=P.Y*.01;
    for(auto G:Guns) if(FMath::Abs(Y-G)<1.28 && FMath::Abs(X+(G>0?14:0)+.37)<1.85) return true;
    const FVector2D Houses[]={{-69,-23},{-59,-49},{-71,-44},{245,-13},{230,-48},{191,122},{-58,126},{-61,153}};
    for(auto H:Houses) if(FMath::Abs(X-H.X)<4.55 && FMath::Abs(Y-H.Y)<3.6) return true;
    for(int i=0;i<24;i++) if(FMath::Abs(X+31+(i/8)*8)<1.78 && FMath::Abs(Y+24+(i%8)*6)<1.38) return true;
    return false;
}
void AChalmette::BeginPlay() {
    Super::BeginPlay();
    const TCHAR* Names[]={TEXT("Regular"),TEXT("Militia"),TEXT("Infantry"),TEXT("Fusilier"),TEXT("AmericanLeg"),TEXT("BritishLeg")};
    for(auto N:Names) {
        auto* C=NewObject<UInstancedStaticMeshComponent>(this);
        C->SetupAttachment(RootComponent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Bayou/Models/%s.%s"),N,N)));
        C->RegisterComponent();
        Units.Add(C);
    }
    FRandomStream Rand(1815);
    for(int i=0;i<6;i++) {
        auto& A=Columns[i];
        for(int j=0;j<A.Ranks;j++) for(int k=0;k<A.Files;k++) {
            int Suit=i==5?Rand.RandRange(0,1):Rand.RandRange(2,3);
            Roster.Add(Soldier{i,Suit,(j-.5*(A.Ranks-1))*1.61+Rand.FRandRange(-.13,.13),
                (k-.5*(A.Files-1))*1.03+Rand.FRandRange(-.115,.115),Rand.FRandRange(.95,1.065),Rand.FRandRange(-5,5)});
        }
    }
    for(int j=0;j<2;j++) for(int k=0;k<160;k++) {
        double Y=-5.7-1.105*k+.37*j+Rand.FRandRange(-.11,.11);
        bool Gap=FMath::Abs(Y+43)<1.59;
        for(auto G:Guns) if(FMath::Abs(Y-G)<2.45) Gap=true;
        if(!Gap) Roster.Add(Soldier{-1,Rand.FRand()<(Y<-87?.69:.19)?1:0,-.19-1.59*j+Rand.FRandRange(-.14,.14),Y,Rand.FRandRange(.955,1.035),Rand.FRandRange(-12,12)});
    }
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Bayou/M_Powder.M_Powder"));
    auto* Plane=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Plane.Plane"));
    for(int i=0;i<72;i++) {
        auto* C=NewObject<UStaticMeshComponent>(this);
        C->SetupAttachment(RootComponent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(Plane);
        C->SetCastShadow(false);
        C->RegisterComponent();
        auto* M=C->CreateDynamicMaterialInstance(0,Material);
        M->SetScalarParameterValue(TEXT("Seed"),Rand.FRandRange(0,22));
        Clouds.Add(C);Smoke.Add(M);
    }
    Report=LoadObject<USoundWave>(nullptr,TEXT("/Game/Bayou/Report.Report"));
    Volley=LoadObject<USoundWave>(nullptr,TEXT("/Game/Bayou/Volley.Volley"));
    March();
    UE_LOG(LogTemp,Display,TEXT("BAYOU_BATTLE %d figures, %d smoke sheets"),Roster.Num(),Clouds.Num());
}
void AChalmette::March() {
    for(auto& Batch:Batches) Batch.Reset();
    const double Time=Elapsed;
    for(auto& S:Roster) {
        double X=S.X,Y=S.Y,Heading=S.Angle,Step=0;
        double Offset=S.X*.316+S.Y*.104+S.Angle*.153;
        bool Moving=false;
        if(S.Group>=0) {
            const auto& A=Columns[S.Group];
            bool Returns=S.Group<4;
            double Alpha=Ease((Time-A.Start)/(A.End-A.Start));
            if(Returns) Alpha-=.88*Ease((Time-72)/44);
            X+=A.X-Alpha*A.Travel;
            Y+=A.Y+Alpha*A.Flank;
            double Turn=Returns?Ease((Time-70)/7):S.Group==5?Ease((Time-74)/6):0.;
            Heading+=(S.Group==5?0:180)+Turn*180-FMath::RadiansToDegrees(atan2(A.Flank,A.Travel));
            Moving=(Time>A.Start && Time<A.End) || (Returns && Time>72 && Time<116);
            if(Moving) Step=sin((Time>72 && Returns?9.4:7.5)*Time+Offset);

        }
        if(S.Group<0) Heading+=2.3*sin(Time*1.22+Y)+.8*sin(Time*3+X);
        FVector Feet(X*100,Y*100,0);
        Feet.Z=Terrain(Feet);
        auto Rot=FRotator(0,Heading,0).Quaternion();
        FVector Scale(S.Scale);
        // Pivot at the waist so leaning into a stride never pulls the torso off the hips.
        double Load=Moving?1.:0.;
        double Breathing=sin(Time*2.2+Offset);
        double Raise=-4.8*Step*Step+.29*Breathing;
        FVector Waist(0,0,89*S.Scale);
        auto Lean=Rot*FRotator(-2.-Load*5.3+1.7*sin(Offset)+Breathing*.9,Step*4.7,Step*2.5+sin(Offset)*1.24).Quaternion();
        Batches[S.Uniform].Emplace(Lean,Feet+Waist-Lean.RotateVector(Waist)+FVector(0,0,Raise),Scale);
        for(int Side:{-1,1}) {
            const FVector Hip(0,9.7*Side,89.+Raise);
            Batches[S.Uniform<2?4:5].Emplace(Rot*FRotator((Step*21+4)*Side,0,0).Quaternion(),Feet+Rot.RotateVector(Hip*S.Scale),Scale);
        }
    }
    for(int i=0;i<6;i++) {
        auto* C=Units[i].Get();
        if(C->GetInstanceCount()==0) C->AddInstances(Batches[i],false,false,false);
        else C->BatchUpdateInstancesTransforms(0,Batches[i],false,true,true);
    }
    LastPose=Elapsed;
}
void AChalmette::Seek(float T) {
    Elapsed=FMath::Clamp(T,0.f,120.f);
    LastPose=-1;
}
void AChalmette::Advance(float Dt,FVector Eye) {
    float Old=Elapsed;
    if(!Paused) Elapsed=FMath::Min(120.f,Elapsed+Dt);
    if(Elapsed>=120) Paused=true;
    if(LastPose<0 || LastPose!=Elapsed) March();
    for(int i=0;i<Clouds.Num();i++) {
        auto* C=Clouds[i].Get();
        int G=i%12,L=i/12;
        double Start=(G<8?9.:54.)+FMath::Fmod(2.77*G,6.2)+L*.117;
        double Period=6.96+.209*G;
        double Stop=G<8?88.:109.;
        double Phase=FMath::Fmod(Elapsed-Start,Period);
        double Age=Phase/(L<3?6.3:3.73);
        bool Visible=Elapsed>=Start && Elapsed-Phase<Stop && Age<1;
        C->SetVisibility(Visible);
        if(!Visible) continue;
        double Spread=L<3?0:(L-2)*2.31;
        FVector Position((G<8?1.86:-12.22)+Age*(5+L*.67),Guns[G]-Spread+Age*(6+sin(i)*3),0);
        Position*=100;
        Position.Z=(G<8?424:353)+Age*(460+165*cos(i))+L*11;
        if(Elapsed>Old && Phase<=Elapsed-Old && (L==0||L==3)) {
            auto* Sound=L==0?Report.Get():Volley.Get();
            if(Sound) UGameplayStatics::PlaySoundAtLocation(this,Sound,Position,static_cast<float>(.68/(1+FVector::Dist(Eye,Position)*.00032)),.95+.047*sin(i+Elapsed));
        }
        auto Aim=FRotationMatrix::MakeFromZX((Eye-Position).GetSafeNormal(),FVector::RightVector).ToQuat();
        C->SetWorldLocationAndRotation(Position,Aim);
        double Size=(L<3?2.3:1.2)+Age*(L<3?18:9);
        C->SetWorldScale3D(FVector(Size*1.21,Size,1));
        Smoke[i]->SetScalarParameterValue(TEXT("Age"),Age);
    }
}
FString AChalmette::Phase() const {
    return Elapsed<6?TEXT("Deployment"):Elapsed<37?TEXT("British advance"):Elapsed<58?TEXT("Assault on Line Jackson"):
        Elapsed<74?TEXT("Attack falters"):Elapsed<99?TEXT("East bank retreat"):Elapsed<120?TEXT("West bank overrun"):TEXT("East bank holds");
}
